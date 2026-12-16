# Limitations and safeguards

- This is not production-ready and does not implement authentication or
  server-side authorization. Public filtering/export behaviour is a tested
  prototype rule, not an access-control solution.
- The source specifications state that backend, database, deployment,
  authentication, and data-processing ADRs are pending or proposed. This
  implementation does not change those decisions.
- All bundled values are synthetic. No claim is made about KPPN, APBN, TKD, or
  regional performance.
- IKPA averages are explicitly unweighted illustrative calculations because no
  authorised official methodology was supplied.
- The PDF report is a compact tabular export (first 25 rows) intended for
  demonstration; pagination, signature, and archival policy are out of scope.
