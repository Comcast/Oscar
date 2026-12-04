# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Strong finite domains for the Python API and versioned process boundary."""
from enum import Enum


class ConfigType(Enum):
    """Explicit engine edition, with stable wire names independent of ordinal values.

    These are selectors, not assertions of complete specification conformance.
    Membership is validated against ConfigurationFileTypeConstants by integration tests.
    """

    DOCSIS_1_0 = "docsis-1.0"
    DOCSIS_1_1 = "docsis-1.1"
    DOCSIS_2_0 = "docsis-2.0"
    DOCSIS_3_0 = "docsis-3.0"
    DOCSIS_3_1 = "docsis-3.1"
    DOCSIS_4_0 = "docsis-4.0"
    DPOE_1_0 = "dpoe-1.0"
    DPOE_2_0 = "dpoe-2.0"
    DPOG_1_0 = "dpog-1.0"
    PACKETCABLE_1_0 = "packetcable-1.0"
    PACKETCABLE_1_5 = "packetcable-1.5"
    PACKETCABLE_2_0 = "packetcable-2.0"


class Operation(Enum):
    """Internal request tags; never infer operations from filenames or payload contents."""

    ENCODE = "encode"
    DECODE = "decode"
    TYPES = "types"


class ErrorCategory(Enum):
    """Stable redacted Java failure categories, not exception-message matching."""

    CONFIGURATION = "configuration"
    ENCODE = "encode"
    DECODE = "decode"
    PROTOCOL = "protocol"


class ResponseStatus(Enum):
    """Closed protocol outcomes; unknown outcomes fail instead of implying success."""

    OK = "ok"
    ERROR = "error"
