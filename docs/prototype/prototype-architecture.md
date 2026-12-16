# Prototype architecture

The application is a local, file-backed Streamlit proof of concept. It is not
the pending production architecture described by the ADRs.

```text
Streamlit pages
  -> reusable UI (filters, labels, metadata)
  -> services (loading, filtering, exports)
  -> governance (validation, classification propagation)
  -> analytics (illustrative ranking/distribution/early warning)
  -> optional local Excel inspection + reference mapping
  -> classified local CSV files
```

`data/public`, `data/internal`, and `data/simulated` remain distinct. Default
loading is `SIMULATED`; `KPPN_ALLOWED_CLASSIFICATIONS=PUBLIC` enables a
public-data-only artifact. Excel inspection neither executes code/macros nor
persists uploads. The interface exposes no production login/RBAC claim.

The Streamlit prototype is a deliberate demonstration exception and does not
alter the Next.js/API/database/authentication decisions recorded as pending or
proposed in the project documentation.
