# Prototype dataset dictionary

All records include `dataset_id` and `data_classification`, and all datasets
must have the metadata fields stated in `data/README.md`.

| Dataset/file | Required observation fields | Purpose |
| --- | --- | --- |
| `apbn_monthly.csv` | `period`, `region`, `spending_classification`, `allocation`, `realization` | Illustrative APBN monitoring; percent is realization/allocation × 100. |
| `ikpa_scores.csv` | `period`, `region`, `satker`, `indicator`, `score` | Supplied illustrative indicator scores only; no official formula is inferred. |
| `fiscal_monthly.csv` | `period`, `region`, `component`, `amount` | Illustrative APBN/TKD regional comparison. |
| `dataset_metadata.csv` | Dataset identity, classification, source, period, definition, owner, validation/publication status and update time | Traceability and publication gate. |
| Reference Excel table | `Kode Satker`, `Uraian Satker-SINGKAT` | Optional local display mapping; no observation values are changed. |

The optional Excel template inspector accepts only non-macro `.xlsx` workbooks
up to 10 MB, with archive and grouped-header checks. Inspection is not
authorisation to publish/import operational data.
