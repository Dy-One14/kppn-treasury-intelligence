from __future__ import annotations

import base64
import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any

import pandas as pd
import streamlit as st


API_ROOT = "https://api.github.com"
DATA_BRANCH = "data"
BATCH_DIR = "ikpa/batches"
REPORT_DIR = "reports"
MAX_JSON_BYTES = 900 * 1024


def _setting(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    if value:
        return str(value)
    try:
        value = st.secrets.get(name)
        return str(value) if value else default
    except Exception:
        return default


def _github_config() -> tuple[str, str, str] | None:
    token = _setting("GITHUB_TOKEN")
    repository = _setting("GITHUB_REPOSITORY")
    branch = _setting("GITHUB_DATA_BRANCH", DATA_BRANCH) or DATA_BRANCH
    if not token or not repository or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        return None
    return token, repository, branch


def _request(method: str, path: str, payload: dict[str, Any] | None = None) -> tuple[int, Any]:
    config = _github_config()
    if config is None:
        raise RuntimeError("GITHUB_TOKEN dan GITHUB_REPOSITORY belum dikonfigurasi di Streamlit Secrets.")
    token, _, _ = config
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(
        f"{API_ROOT}{path}", data=body, method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "KPPN-Treasury-Intelligence",
            **({"Content-Type": "application/json"} if body is not None else {}),
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            raw = response.read()
            return response.status, json.loads(raw.decode("utf-8")) if raw else None
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        if exc.code == 404:
            return 404, None
        if exc.code in (409, 422):
            raise RuntimeError("GitHub menolak perubahan karena konflik atau validasi. Muat ulang data lalu coba kembali.") from exc
        if exc.code in (401, 403):
            raise RuntimeError("GitHub menolak autentikasi/izin. Periksa token dan izin Contents pada repository.") from exc
        raise RuntimeError(f"GitHub API gagal (HTTP {exc.code}): {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError("Tidak dapat terhubung ke GitHub. Periksa koneksi dan coba kembali.") from exc


def _repo_path(path: str) -> str:
    config = _github_config()
    if config is None:
        raise RuntimeError("Konfigurasi GitHub belum lengkap.")
    _, repository, _ = config
    return f"/repos/{repository}/contents/{path}"


def _write_json(path: str, payload: dict[str, Any], message: str) -> None:
    encoded = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    if len(encoded) > MAX_JSON_BYTES:
        raise RuntimeError("Ukuran berkas melebihi batas aman 8 MB untuk penyimpanan GitHub API.")
    config = _github_config()
    if config is None:
        raise RuntimeError("Konfigurasi GitHub belum lengkap.")
    _, _, branch = config
    endpoint = _repo_path(path)
    status, existing = _request("GET", endpoint + f"?ref={branch}")
    body: dict[str, Any] = {
        "message": message,
        "content": base64.b64encode(encoded).decode("ascii"),
        "branch": branch,
    }
    if status == 200 and isinstance(existing, dict) and existing.get("sha"):
        body["sha"] = existing["sha"]
    elif status != 404:
        raise RuntimeError("Tidak dapat memeriksa versi berkas pada branch data.")
    _request("PUT", endpoint, body)


def _read_json(path: str) -> dict[str, Any] | None:
    config = _github_config()
    if config is None:
        return None
    _, _, branch = config
    status, item = _request("GET", _repo_path(path) + f"?ref={branch}")
    if status == 404:
        return None
    content = base64.b64decode(item.get("content", ""))
    return json.loads(content.decode("utf-8"))


def _list_json(directory: str) -> list[dict[str, Any]]:
    config = _github_config()
    if config is None:
        return []
    _, _, branch = config
    status, items = _request("GET", _repo_path(directory) + f"?ref={branch}")
    if status == 404 or not isinstance(items, list):
        return []
    results = []
    for item in items:
        if item.get("type") == "file" and item.get("name", "").endswith(".json"):
            record = _read_json(f"{directory}/{item['name']}")
            if record is not None:
                results.append(record)
    return results


def github_status() -> tuple[bool, str]:
    config = _github_config()
    if config is None:
        return False, "Konfigurasikan GITHUB_TOKEN, GITHUB_REPOSITORY, dan branch data di Streamlit Secrets."
    _, _, branch = config
    try:
        status, _ = _request("GET", _repo_path("") + f"?ref={branch}")
        if status == 404:
            return False, f"Branch '{branch}' belum tersedia pada repository. Buat branch tersebut sebelum mengaktifkan penyimpanan."
        return True, f"GitHub terhubung · branch penyimpanan: {branch}."
    except Exception as exc:
        return False, str(exc)


def database_status() -> tuple[bool, str]:
    """Backward-compatible name used by existing pages; status now refers to GitHub storage."""
    return github_status()


def save_ikpa_batch(batch_id: str, source_filename: str, period: str, satker: pd.DataFrame) -> None:
    if not re.fullmatch(r"IKPA-\d{4}-\d{2}-[a-f0-9]{10}", batch_id):
        raise ValueError("ID batch tidak valid.")
    record = {
        "schema_version": 1,
        "batch_id": batch_id,
        "source_filename": source_filename[:180],
        "period": period,
        "uploaded_at": datetime.now(timezone.utc).isoformat(),
        "row_count": int(len(satker)),
        "payload": json.loads(satker.to_json(orient="records", force_ascii=False)),
    }
    _write_json(f"{BATCH_DIR}/{batch_id}.json", record, f"data: simpan batch IKPA {batch_id}")
    _load_batches_cached.clear()


@st.cache_data(ttl=60, show_spinner=False)
def _load_batches_cached() -> list[dict[str, Any]]:
    return _list_json(BATCH_DIR)


def load_saved_ikpa_batches() -> pd.DataFrame:
    latest_by_period: dict[str, dict[str, Any]] = {}
    for record in _load_batches_cached():
        period = str(record.get("period", ""))
        if period:
            previous = latest_by_period.get(period)
            if previous is None or str(record.get("uploaded_at", "")) > str(previous.get("uploaded_at", "")):
                latest_by_period[period] = record
    frames = [pd.DataFrame(item.get("payload", [])) for item in latest_by_period.values()]
    frames = [frame for frame in frames if not frame.empty]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def save_report_history(record: dict[str, Any], file_bytes: bytes) -> bool:
    try:
        report_id = str(record.get("report_id", ""))
        if not re.fullmatch(r"[A-Za-z0-9-]{8,80}", report_id):
            raise ValueError("ID laporan tidak valid.")
        payload = {
            "schema_version": 1,
            **record,
            "file_base64": base64.b64encode(file_bytes).decode("ascii"),
            "stored_at": datetime.now(timezone.utc).isoformat(),
        }
        _write_json(f"{REPORT_DIR}/{report_id}.json", payload, f"reports: simpan {record.get('file_name', report_id)}")
        _load_reports_cached.clear()
        return True
    except Exception:
        return False


@st.cache_data(ttl=60, show_spinner=False)
def _load_reports_cached(limit: int) -> list[dict[str, Any]]:
    records = _list_json(REPORT_DIR)
    records.sort(key=lambda item: str(item.get("created_at", "")), reverse=True)
    result = []
    for item in records[:max(1, min(int(limit), 100))]:
        item["file_bytes"] = base64.b64decode(item.pop("file_base64", ""))
        result.append(item)
    return result


def load_report_history(limit: int = 30) -> list[dict[str, Any]]:
    try:
        return _load_reports_cached(limit)
    except Exception:
        return []
