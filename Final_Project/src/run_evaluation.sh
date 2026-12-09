set -euo pipefail
python --version
python -m venv /tmp/dse6214-env
/tmp/dse6214-env/bin/python -m pip install -r requirements-training.txt
mkdir -p "$3"
/tmp/dse6214-env/bin/python -m pip freeze > "$3/runtime_requirements_freeze.txt"
/tmp/dse6214-env/bin/python --version > "$3/python_version.txt"
/tmp/dse6214-env/bin/python evaluate_final.py --model "$1" --test "$2" --output "$3" --confirm-final-evaluation
