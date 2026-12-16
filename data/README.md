# Data intake for the prototype

This prototype reads CSV files only. Store them by classification: `public/`,
`internal/`, and `simulated/`. The application ships with synthetic data in
`simulated/` and does not read `internal/` automatically.

Each dataset requires a metadata row in `dataset_metadata.csv` with:
`dataset_id`, `dataset_name`, `data_classification`, `data_source`,
`reporting_period`, `indicator_definition`, `data_owner`,
`validation_status`, `publication_status`, and `last_updated_at`.

Allowed classifications are `PUBLIC`, `INTERNAL`, and `SIMULATED`.
Observations must carry `dataset_id` and `data_classification`; this lets the
service validate provenance per record. Valid statuses are `Draft`, `In
Review`, `Validated`, and `Rejected`. A public report accepts only `PUBLIC`
records whose metadata is `Validated` and `Published`.

Before a file is used, the service verifies required metadata, classification,
and record-to-metadata classification agreement. Invalid inputs are rejected.
Never place operational or restricted files in this repository. Internal files
are ignored by Git and require explicit, authorised local handling.
