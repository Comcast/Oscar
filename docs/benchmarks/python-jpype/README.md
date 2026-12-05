# Python subprocess / JPype measurements

Measured on 2026-12-04/05 UTC in the same Ubuntu 22.04.5 development VM: eight
logical CPUs (host model Intel Core i7-13700HX), approximately 15 GiB guest RAM,
Linux 6.8.0-149, CPython 3.10.12, OpenJDK 21.0.13.1 and JPype1 1.7.1.

Both implementations use the same full finalized DOCSIS 3.1 profile (132 bytes),
public lab key, 256 MiB Java heap and independent Java expected binary/text.
Every timed operation asserts exact parity. Roundtrip means decode then encode.
Counts are separate batches with four concurrent Python callers. JPype serializes
Java operations internally; this benchmark measures a contended application workload.

The original run uses the frozen subprocess wheel from revision
`85d62bd80193177b19267b40b26a809ba849c14d`, SHA-256
`a418f6bc80487f235172e99c00f02ac649fe7766bd43f6b5554a8e28ad3aa8e2`.
Its actual runtime was executed, rather than a reconstructed subprocess wrapper.
The original harness and full output are preserved here. The current
[harness](../../../python/benchmarks/compare.py) additionally records native JVM
start time, source/engine hashes and separate original readiness probes.

One complete original run took approximately 73 minutes. Three fresh-process
JPype runs provide variation checks. Tables use the median of each metric across
those runs; different cells can therefore come from different trials. All raw
samples and each trial's environment/hashes remain in the JSON files.

## Batch wall time

| Operation | Count | Original seconds | JPype seconds | Wall-time ratio |
| --- | ---: | ---: | ---: | ---: |
| encode | 1 | 1.971 | 0.017 | 118.3x |
| encode | 10 | 12.933 | 0.199 | 65.1x |
| encode | 100 | 165.825 | 1.209 | 137.1x |
| encode | 1000 | 1284.697 | 5.680 | 226.2x |
| decode | 1 | 1.499 | 0.014 | 108.2x |
| decode | 10 | 8.244 | 0.072 | 115.1x |
| decode | 100 | 77.800 | 0.545 | 142.7x |
| decode | 1000 | 833.271 | 5.604 | 148.7x |
| roundtrip | 1 | 2.187 | 0.034 | 64.9x |
| roundtrip | 10 | 17.412 | 0.139 | 125.6x |
| roundtrip | 100 | 191.673 | 1.093 | 175.4x |
| roundtrip | 1000 | 1760.372 | 11.822 | 148.9x |

## Per-call latency and throughput at 1000 operations

Latency includes lock/queue wait and parity checking; it is not the reciprocal
of batch throughput. p95 uses the nearest-rank definition. The CSV supplies all
metrics at every operation count.

| Backend / operation | Mean ms | Median ms | p95 ms | Operations/s |
| --- | ---: | ---: | ---: | ---: |
| original encode | 5134.942 | 4941.126 | 7543.014 | 0.78 |
| JPype encode | 22.644 | 7.490 | 90.008 | 176.05 |
| original decode | 3329.017 | 3229.933 | 4212.483 | 1.20 |
| JPype decode | 22.277 | 6.110 | 93.450 | 178.45 |
| original roundtrip | 7038.045 | 6781.235 | 9068.323 | 0.57 |
| JPype roundtrip | 47.110 | 22.572 | 145.754 | 84.59 |

## Cold start

Three fresh original cold workers and the three complete JPype workers provide
the following medians. These scopes differ: the old types/readiness request
launches and discards a Java process; JPype readiness retains a validated JVM,
engine, classes and private cache. Each original encode/decode launches Java again.
The old full-run initialization number is options discovery only, not JVM startup.

| Observation | Original seconds | JPype seconds |
| --- | ---: | ---: |
| Import | 0.0126 | 0.0337 |
| Readiness (different scopes) | 0.4916 | 1.1649 |
| First encode after readiness | 0.9953 | 0.7246 |
| First decode after encode | 0.9682 | 0.0406 |

JPype's native startJVM portion alone: 0.3417 s median. Original java -version
process probe: 0.0622 s median. These are diagnostics with different work,
not an equivalent pure-JVM speed comparison. End-to-end cold request sequences
and first-call costs above are the meaningful application observations.

## Limits and reproducibility

This is one fixture on one shared VM, with uncontrolled background load, OS cache
and JIT effects. The baseline has one full trial; JPype has three. Small batches
show warmup/scheduling variation. Results establish this workload's measured
improvement, not universal speed, external-device interoperability, memory bounds
or native Windows/macOS acceptance. There are no timing assertions in unit tests.

Run each backend in a fresh Python process using the harness's --help arguments.
Supply the archived wheel via --legacy-wheel for the original backend; a current
wheel of the same version is not the baseline. Set PYTHONPATH to python/src and
OSCAR_JAR to the candidate shaded JAR for the JPype benchmark. Use --workers 4
and all default counts; --cold-only is only for separate readiness observations.
The original harness predates the additional metadata/probe fields; its immutable
results are retained verbatim rather than filled with inferred observations.

[Raw original](subprocess.json), [JPype trial 1](jpype-1.json),
[trial 2](jpype-2.json), [trial 3](jpype-3.json), [all metrics CSV](comparison.csv),
[original cold 1](subprocess-cold-1.json), [2](subprocess-cold-2.json),
[3](subprocess-cold-3.json), [final execution log](final-executions.json).

Integrity hashes are recorded in [SHA256SUMS](SHA256SUMS).
