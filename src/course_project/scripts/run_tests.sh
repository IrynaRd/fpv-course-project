#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
python3 -m pytest test --ignore=test/test_copyright.py \
    --ignore=test/test_flake8.py --ignore=test/test_pep257.py -v