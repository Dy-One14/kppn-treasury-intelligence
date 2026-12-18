# Prototype data governance

Every CSV dataset must have a `dataset_metadata.csv` row with the ten fields
listed in `data/README.md`. The validator rejects missing metadata, invalid
classification/status, missing record provenance, unknown dataset IDs, and
record/metadata classification mismatches.

| Classification | Rule |
| --- | --- |
| PUBLIC | Only authorised and publishable information with an identifiable source. Public reports require `Validated` plus `Published`. |
| INTERNAL | Only explicitly authorised prototype data; never commit or deploy it publicly. |
| SIMULATED | Synthetic demonstration values. It is labelled in UI and export and is never presented as official performance. |

When datasets are combined, every record retains `dataset_id` and
`data_classification`; the result receives the most restrictive source label:
`INTERNAL` > `SIMULATED` > `PUBLIC`. The public-report guard rejects everything
other than validated, published `PUBLIC` data. Each page declares the classifications it is allowed to load. The Executive Dashboard and Reporting Center explicitly load PUBLIC plus SIMULATED datasets; the IKPA page reads only the curated PUBLIC IKPA dataset. Classifications are never silently blended.

Internal directory contents are Git-ignored. This is an accidental-commit
control, not a substitute for approved storage or server-side access control.
