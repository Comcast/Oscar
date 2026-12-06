# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Semantic results for standalone Python build tooling, independent of the codec."""
from pathlib import Path
from typing import NewType

# Newly assembled complete wheel path; source builder owns validation/publication.
BuiltWheelPath = NewType("BuiltWheelPath", Path)
