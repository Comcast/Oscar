# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
"""Fresh-process regression for numeric API Java handle lifetimes on reused Python workers."""
from concurrent.futures import ThreadPoolExecutor

from oscar import ConfigType, NumericRepresentation, OscarCodec
from oscar.runtime import JavaRuntime


def main() -> None:
    """Check both presentations and metadata leave every automatically attached worker detached."""
    codec = OscarCodec(ConfigType.DOCSIS_3_1)
    original = codec.encode("Docsis { DownstreamChannelList { DefaultScanning decimal:30; } }")
    methods = JavaRuntime._attachment_methods
    if methods is None:
        raise AssertionError("attachment probe was not initialized")
    probe = methods[0]

    def operation(index: int) -> None:
        """Reuse one native worker repeatedly without preserving temporary Java arguments."""
        if probe():
            raise AssertionError("worker was unexpectedly attached before operation")
        for mode in NumericRepresentation:
            text = codec.decode(original, numeric_representation=mode)
            if probe():
                raise AssertionError(
                    "decode retained an automatic worker attachment: " + mode.value
                )
            if codec.encode(text) != original:
                raise AssertionError("numeric roundtrip changed public fixture bytes")
            if probe():
                raise AssertionError("encode retained an automatic worker attachment")
        if (
            len(
                tuple(
                    field
                    for field in codec.tlv_definitions()
                    if field.display_format is not None and field.path[0] == 41
                )
            )
            != 7
        ):
            raise AssertionError("numeric metadata snapshot was incomplete")
        if probe():
            raise AssertionError("metadata retained an automatic worker attachment")

    with ThreadPoolExecutor(max_workers=4) as pool:
        tuple(pool.map(operation, range(16)))
    print("Numeric worker attachment checks passed")


if __name__ == "__main__":
    main()
