#!/usr/bin/env python3
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest

SCRIPT = Path(__file__).with_name("run_cross_family_batch.py")
spec = importlib.util.spec_from_file_location("xf", SCRIPT)
xf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(xf)


OPS = {
    "mcolgather.ew": "gather", "mrowgather.ew": "gather",
    "mcolid.ew": "id", "mrowid.ew": "id",
    "mcolshift.ew.x": "shift", "mrowshift.ew.x": "shift",
    "mcolzip.ew": "zip", "mcolunzip.ew": "zip", "mrowzip.ew": "zip", "mrowunzip.ew": "zip",
    "mreduceadd.col": "reduce", "mreduceadd.row": "reduce",
    "mreducemax.col": "reduce", "mreducemax.row": "reduce",
    "mreducemin.col": "reduce", "mreducemin.row": "reduce",
    "mrowscatadd.ew": "scatter", "mcolscatadd.ew": "scatter",
    "mrowscatmax.ew": "scatter", "mcolscatmax.ew": "scatter",
}


class FakeModel:
    INSTRUCTIONS = tuple(OPS)

    @staticmethod
    def evaluate(op, dtype, operands, shift=None):
        fam = OPS[op]
        if fam == "id":
            return {"outputs": [[j for i in range(4) for j in range(4)]], "lines": None}
        if fam == "zip":
            a, b = operands["dst0"], operands["dst1"]
            return {"outputs": [list(a), list(b)], "lines": None}
        if fam == "scatter":
            a, b = operands["dst"], operands["values"]
            return {"outputs": [[(x + y) & 0xffffffff for x, y in zip(a, b)]], "lines": None}
        if fam == "gather":
            return {"outputs": [list(operands["src"])], "lines": None}
        if fam == "shift":
            return {"outputs": [list(operands["src"])], "lines": None}
        if fam == "reduce":
            return {"outputs": [list(operands["src"])], "lines": None}
        raise AssertionError(fam)


def fake_base():
    family_defs = {
        "gather": ["mcolgather.ew", "mrowgather.ew"],
        "id": ["mcolid.ew", "mrowid.ew"],
        "shift": ["mcolshift.ew.x", "mrowshift.ew.x"],
        "zip": ["mcolzip.ew", "mcolunzip.ew", "mrowzip.ew", "mrowunzip.ew"],
        "reduce": ["mreduceadd.col", "mreduceadd.row", "mreducemax.col", "mreducemax.row", "mreducemin.col", "mreducemin.row"],
        "scatter": ["mrowscatadd.ew", "mcolscatadd.ew", "mrowscatmax.ew", "mcolscatmax.ew"],
    }
    dt = {"i32": {"desc": 0x40000020, "mlir": "i32", "spec": "Int32", "bits": 32, "fp": False}}
    idt = {"i32": {"desc": 0x40000020, "mlir": "i32", "spec": "Int32", "bits": 32, "legal": True}}
    ops = {op: {"fam": fam, "roles": ()} for fam, group in family_defs.items() for op in group}
    supported = {fam: {"i32"} for fam in family_defs}

    def pack(dtype, elems):
        return [int(x) & 0xffffffff for x in elems]

    idx_patterns = {
        "identity": [j for i in range(4) for j in range(4)],
        "per_line": [(i + j) % 4 for i in range(4) for j in range(4)],
        "dup_pair": [j // 2 for i in range(4) for j in range(4)],
        "all_to_one": [1] * 16,
    }

    def pack_idx(dtype, pattern):
        return list(idx_patterns[pattern])

    return SimpleNamespace(
        OPS=ops, DTYPES=dt, IDTYPES=idt, SPEC_SUPPORTED=supported,
        pack=pack, pack_idx=pack_idx,
    )


class CrossFamilyGeneratorTests(unittest.TestCase):
    def setUp(self):
        self.B = fake_base()
        self.M = FakeModel()

    def test_instruction_catalog_is_20(self):
        self.assertEqual(len(self.B.OPS), 20)
        self.assertEqual(set(self.B.OPS), set(self.M.INSTRUCTIONS))

    def test_full_pair_count_and_cross_family_only(self):
        cases = xf.build_all_cases(self.B, self.M, 20261211)
        self.assertEqual(len(cases), 720)
        self.assertEqual(len({tuple(c["instruction_sequence"]) for c in cases}), 284)
        for c in cases:
            self.assertNotEqual(c["families"][0], c["families"][1])
            self.assertEqual(len(c["instruction_sequence"]), 2)
            self.assertEqual(c["dtype"], "i32")
            self.assertEqual(c["index_dtype"], "i32")

    def test_five_representative_pilots_exist(self):
        cases = xf.build_all_cases(self.B, self.M, 20261211)
        pilots = xf.select_pilots(cases)
        self.assertEqual(len(pilots), 5)
        self.assertEqual([c["instruction_sequence"] for c in pilots], [
            ["mcolid.ew", "mcolgather.ew"],
            ["mcolzip.ew", "mrowscatadd.ew"],
            ["mcolgather.ew", "mreduceadd.col"],
            ["mcolshift.ew.x", "mrowzip.ew"],
            ["mrowscatmax.ew", "mrowgather.ew"],
        ])

    def test_mlir_has_two_ame_ops_and_ownership_helpers(self):
        cases = xf.build_all_cases(self.B, self.M, 20261211)
        for c in xf.select_pilots(cases):
            mlir = xf.render_mlir(self.B, c)
            op_lines = [line for line in mlir.splitlines()
                        if line.strip().startswith(("%result_s", "%pair_s")) and " = ame." in line]
            self.assertEqual(len(op_lines), 2, c["case_id"])
            self.assertIn("@ame_test_acquire", mlir)
            self.assertIn("@ame_test_release", mlir)
            self.assertIn("%desc = arith.constant 1073741856 : i64", mlir)
            settyp_lines = [line for line in mlir.splitlines() if "ame.msettyp" in line]
            self.assertTrue(settyp_lines)
            self.assertTrue(all(", %desc :" in line for line in settyp_lines))
            self.assertIn("llvm.extractvalue", mlir) if "zip" in c["families"] else None

    def test_check_c_argument_count_matches_mlir_signature(self):
        cases = xf.build_all_cases(self.B, self.M, 20261211)
        for c in xf.select_pilots(cases):
            csrc = xf.render_check_c(c)
            expected_ptrs = len(c["external_inputs"]) + sum(2 if f == "zip" else 1 for f in c["families"])
            self.assertIn(f"extern void probe_{xf._slug(c['case_id'])}({', '.join(['uint32_t *'] * expected_ptrs)});", csrc)
            self.assertIn("AMESTATUS=", csrc)
            self.assertIn("OUT0=", csrc)

    def test_sequential_oracle_wires_prior_output(self):
        cases = xf.build_all_cases(self.B, self.M, 20261211)
        pilot = next(c for c in xf.select_pilots(cases) if c["instruction_sequence"] == ["mcolgather.ew", "mreduceadd.col"])
        first = pilot["oracle"]["step_outputs"][0]["outputs"][0]
        second = pilot["oracle"]["step_outputs"][1]["outputs"][0]
        self.assertEqual(first, second)
        self.assertEqual(pilot["step_inputs"][1]["src"], {"from_step": 0, "output": 0})


if __name__ == "__main__":
    unittest.main(verbosity=2)
