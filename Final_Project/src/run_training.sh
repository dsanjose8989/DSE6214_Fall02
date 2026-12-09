set -euo pipefail
python --version
python -m venv /tmp/dse6214-env
/tmp/dse6214-env/bin/python -m pip install -r requirements-training.txt
/tmp/dse6214-env/bin/python train.py --data "$1" --output "$2"
