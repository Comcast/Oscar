#!/usr/bin/env bash
# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
# Execute the copied QA policy engine; never install packages or write Git state.
set -euo pipefail
exec python3 -B "$(dirname -- "${BASH_SOURCE[0]}")/dev-scripts/qa/runner.py" "$@"
