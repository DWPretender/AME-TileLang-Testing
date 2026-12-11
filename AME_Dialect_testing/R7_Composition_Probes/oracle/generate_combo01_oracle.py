import json
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path("src/reference").resolve()))
import ame_model as M

A = list(range(1, 17))
B = list(range(101, 117))

Z1, Z2 = M.zip_col(A, B)
A2, B2 = M.unzip_col(Z1, Z2)

def matrix(x):
    return [x[i*4:(i+1)*4] for i in range(4)]

result = {
    "case_id": "R7-COMBO-01",
    "instruction_sequence": [
        "mcolzip.ew",
        "mcolunzip.ew"
    ],
    "dtype": "i32",
    "shape": "4x4",
    "inputs": {
        "A": matrix(A),
        "B": matrix(B)
    },
    "intermediate": {
        "zip_ms1": matrix(Z1),
        "zip_ms2": matrix(Z2)
    },
    "expected": {
        "A": matrix(A2),
        "B": matrix(B2)
    },
    "checks": {
        "A_match": A2 == A,
        "B_match": B2 == B
    },
    "oracle": "ame_model.py",
    "oracle_version": "ame-oracle/1.0"
}

canonical = json.dumps(
    result, sort_keys=True, separators=(",", ":")
).encode()

result["oracle_output_sha256"] = hashlib.sha256(canonical).hexdigest()

out = Path(
    "AME_Dialect_testing/R7_Composition_Probes/oracle/"
    "R7-COMBO-01-oracle.json"
)

out.write_text(json.dumps(result, indent=2) + "\n")

print("Saved:", out)
print("SHA256:", result["oracle_output_sha256"])
print("A_MATCH:", A2 == A)
print("B_MATCH:", B2 == B)
