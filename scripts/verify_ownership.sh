#!/bin/bash
set -euo pipefail
script_dir=$(cd -- "$(/usr/bin/dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec /usr/bin/python3 -B "$script_dir/backend_workflows.py" verify-ownership "$@"
