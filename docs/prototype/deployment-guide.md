# Public-data-only demonstration deployment

1. Obtain written approval for the target platform and public dataset/source.
   This guide does not approve a production deployment or close any ADR.
2. Build a separate deployment artifact containing only `data/public/` CSVs
   and their complete metadata. Do not include `data/internal/` or
   `data/simulated/` when demonstrating official public data.
   Set `KPPN_ALLOWED_CLASSIFICATIONS=PUBLIC` in the deployment environment.
3. Ensure each public metadata row is `Validated` and `Published`; run
   `pytest -q` before release.
4. Place secrets outside the repository. This prototype has no required secret.
5. Serve only over approved TLS infrastructure and use an approved server-side
   authorization architecture before any internal data is introduced.
6. Perform a smoke test: landing page, all five pages, filtering, transparency
   panel, rejected public export for a non-public record, and public Excel/PDF
   export for an authorised public record.

No public hosting is configured or implied by this repository.
