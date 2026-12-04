# AI adapter design template

This is a design contract, not an executable SDK/client.
[Provider guidance](../../skills/ai-integration/references/providers.md)

Define a provider adapter that owns credential injection, supported endpoint/revision,
request serialization, model discovery/capabilities, streaming decoding and typed
errors. The application owns permission, payload preview, request budgets, session
identity, accepted settings and result adoption. UI code owns presentation only.

Record:

- Provider, official origin, API family/revision and SDK pin.
- Credential source, supported auth headers and workspace/project requirements.
- Catalog method, pagination/limits, cache age and capability evidence.
- Request mapping from a frozen approved payload; output/token/byte/time limits.
- Response/block/event mapping, terminal-state validation and partial-result policy.
- Error categories and retry/duplicate-cost policy.
- Session generation ID, cancellation and rejection of late callbacks.
- Secret redaction, credential deletion and optional OS vault responsibility.
- Storage/retention options and their documented limits.
- Synthetic contract fixtures and separately recorded live test results.

Do not expose a generic arbitrary HTTP/headers editor as the default setup UI.
Keep optional tools disabled until the application defines their execution policy.
