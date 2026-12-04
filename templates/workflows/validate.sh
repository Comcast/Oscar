#!/usr/bin/env bash
set -euo pipefail
python3 dev-scripts/validation/check.py
python3 -m unittest discover -s tests -v
