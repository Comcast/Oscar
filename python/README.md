# OSCAR Python

`OscarCodec` provides typed memory and atomic-file configuration encode/decode
through JPype1 and the bundled OSCAR Java engine. Requires standard CPython 3.10+
and matching 64-bit Java 21+. The wheel declares `JPype1>=1.7.1,<1.8`; JPype's
packaging dependency and native platform wheel are resolved separately.

Install dependencies with `--only-binary=:all:`. End users need no Maven, Java
compiler, C/C++ compiler or checkout when compatible prebuilt wheels exist.
Import/construction are lazy; codec instances share one JVM and serialize Java
operations. There is no hard embedded timeout or JVM restart. Use spawn for
multiprocessing and do not fork after startup.

The wheel is an additional GitHub release asset; OSCAR PyPI publication is out
of scope. See [installation/API/lifecycle](../docs/user/python.md),
[build/test methodology](../docs/development/testing/api-roundtrip-tests.md) and
[migration evidence](../docs/development/python/jpype-review.md).
