# ADR-007: GitHub-backed file storage for the Streamlit prototype

- **Status:** Accepted for the current prototype only
- **Date:** 2026-12-18
- **Decision scope:** IKPA upload batches and Reporting Center file history

## Context
The prototype is deployed on Streamlit Community Cloud, where the local filesystem is not durable. The project owner selected GitHub and Streamlit as the current infrastructure and explicitly deferred an external database service.

## Decision
Use the existing private GitHub repository as versioned file storage. Keep application code on `main` and store normalized IKPA batches and report archives on a separate `data` branch. Streamlit server-side code accesses the GitHub Contents API using a fine-grained token stored only in Streamlit Secrets. The token is restricted to the selected repository and requires Contents read/write plus Metadata read access.

## Consequences and controls
- The data branch must be created before persistent writes are enabled.
- The app does not expose the token to browser clients.
- Each uploaded batch and report archive is stored as a JSON file, preserving Git history.
- Writes use the GitHub Contents API and the current file SHA when replacing a path; conflicts are surfaced and are not force-pushed.
- Per-file payloads are capped at 900 KB for predictable Contents API behavior.
- GitHub is not a relational or transactional database. This approach is suitable only for low-volume prototype workloads; larger files, high write concurrency, or operational/audit requirements require a new architecture review.
- Only explicitly approved PUBLIC datasets may be uploaded to this public-facing application.
