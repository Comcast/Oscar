# Diagnostic investigation

[Templates](README.md)

## Observed failure

State the observed phase, last confirmed successful phase, environment and revision.

## Evidence and limits

Record available logs/source/tests. Separate confirmed facts from hypotheses;
missing logs cannot be reconstructed by adding logging later.

## Diagnostic contract

Identify stable code, safe message, owning layer, bounded log destination and
reviewable report path. Test exclusion of reflected secrets/untrusted error text.

## Regression and live follow-up

Record the smallest reproducer and remaining real-environment checks. Improved
messages alone do not establish that the original operation now succeeds.
