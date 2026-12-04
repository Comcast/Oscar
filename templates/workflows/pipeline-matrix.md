# CI/CD pipeline matrix

[Workflow templates](README.md)

| Trigger | Exact ref | Shared checks | Security checks | Native package/lifecycle | Publish permission | Required result |
| --- | --- | --- | --- | --- | --- | --- |
| PR | Reviewed PR revision | Style/unit/integration | Applicable CodeQL/audits/hygiene without privileged secrets | Declared preflight/matrix | None | All required gates |
| master/main push | Branch commit | Shared CI | Same security policy | Declared matrix | None by default | All required gates |
| Release tag | Tag's validated commit | Same CI | Same required security plus signing policy | Every supported deliverable | Final gated job only | Complete expected artifact set |
| Scheduled audit | Declared branch revision | Required audit preparation | Fresh advisory/analysis results | None unless required | None | Visible findings/failures |

Specify actual workflow names, runners, languages, all lockfiles, CodeQL private
repo availability, severity policy, action pins and aggregate result expressions.
Review missing/skipped/canceled jobs and same-run artifact identity. Keep the
release graph immutable; do not enable publication merely by copying this template.
