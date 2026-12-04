# Optional AI integration contract

[Templates](README.md)

| Decision | Required record |
| --- | --- |
| Scope | Offline behavior, authoritative data owner, allowed commentary/actions |
| Identity | Provider/auth method, verified current endpoint contract, account switching |
| Credentials | Session or approved OS storage, denied/locked/expired/deleted behavior |
| Budgets | Auth/catalog/event/total/report bytes, event count, deadlines, memory |
| Approval | Frozen exact bytes, readable preview, model/destination, single-use binding |
| Evidence | IDs, units/scopes, missing values, semantic rejection rules |
| Streaming | Chunk/newline handling, terminal success, truncation/refusal/cancel |
| UI lifecycle | Generation identity, stale callback rejection, parent-close cleanup |
| Diagnostics | Safe phase codes, logger owner, excluded private material |
| Validation | Mocks, isolated storage tests and separately authorized live checks |

No token, personal vault entry or private provider body belongs in this template.
