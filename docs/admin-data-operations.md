# Admin Data Operations

## Access
Configure `ADMIN_PASSWORD` in Streamlit Secrets. Admin access is disabled if the secret is absent. Never hardcode the password in Python or commit `secrets.toml`.

## Upload flow
The Admin Data page accepts `.xlsx` workbooks with a `Data` sheet and the KPPN Lubuk Linggau per-satker schema. It checks:
- file type, size, ZIP archive bounds, and macro presence;
- required columns and non-empty satker identifiers;
- unique satker codes;
- numeric indicator values in the 0–100 range;
- non-negative dispensasi SPM reduction.

The preview is not persisted until the administrator confirms publication permission and GitHub storage is available.

## Persistent storage
Configure `GITHUB_TOKEN`, `GITHUB_REPOSITORY`, and `GITHUB_DATA_BRANCH` in Streamlit Secrets. Use a fine-grained token limited to this repository with Contents read/write and Metadata read access. Create the `data` branch before upload. Each batch is stored as a JSON file under `ikpa/batches/`; the newest uploaded batch for a period supersedes the bundled baseline rows for that period while prior versions remain in Git history.

Without GitHub storage configuration, the page is intentionally limited to validation and preview/download. Streamlit Cloud local files are ephemeral and must not be treated as durable storage.

## Governance
Every uploaded batch is tagged PUBLIC by the upload workflow because this public app is intended only for pre-authorized public datasets. The admin must explicitly confirm permission before saving. Do not upload internal/restricted workbooks here. If a dataset is not approved for public display, it must not be stored in the public upload branch.

## Reporting Center dan riwayat laporan

Reporting Center menyediakan laporan gabungan eksekutif serta laporan per modul (APBN, IKPA, dan fiskal regional) dalam format XLSX dan PDF. Workbook Excel memuat seluruh baris yang lolos filter dalam sheet terpisah dan sheet metadata sumber. PDF menyajikan ringkasan tabel (maksimal 35 baris per tabel); gunakan Excel untuk rincian penuh.

- Mode **Analisis internal** dapat menghasilkan dokumen yang memuat `SIMULATED`; dokumen tetap diberi klasifikasi paling ketat dan peringatan bahwa nilainya bukan data resmi.
- Mode **Publikasi publik** hanya dapat menghasilkan dokumen bila semua sumber berklasifikasi `PUBLIC`, berstatus `Validated`, dan `Published`.
- Riwayat tidak tersimpan permanen bila GitHub belum dikonfigurasi atau branch `data` belum tersedia.
- Untuk riwayat lintas sesi/perangkat, konfigurasi GitHub melalui Streamlit Secrets. Metadata dan berkas ekspor disimpan sebagai JSON di folder `reports/` pada branch `data` dan dapat diunduh kembali.
- Jangan commit kredensial GitHub atau admin. Gunakan `.streamlit/secrets.toml.example` sebagai contoh format, lalu masukkan nilai riil melalui pengaturan Secrets pada hosting.

## Pembaruan antarmuka Admin Data

Halaman Admin Data kini memiliki tab Ringkasan, Impor Excel IKPA, Riwayat & dataset, dan Identitas aplikasi. Workbook per satker yang didukung harus berupa `.xlsx`, memiliki sheet `Data`, dan mengikuti kolom standar yang ditetapkan parser. Setelah unggah, sistem menampilkan ringkasan, sampel data, SHA-256 berkas, serta pratinjau tabel sebelum penyimpanan.

Untuk mengaktifkan akses administrator secara lokal, salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, lalu ganti `ADMIN_PASSWORD`, `GITHUB_TOKEN`, `GITHUB_REPOSITORY`, dan `GITHUB_DATA_BRANCH` dengan nilai yang valid. File `secrets.toml` sudah dikecualikan dari Git. Pada Streamlit Community Cloud, masukkan seluruh nilai melalui Settings → Secrets. Tanpa GitHub storage, halaman hanya menyediakan pratinjau dan ekspor Excel; tidak ada perubahan permanen pada dashboard.

Workbook IKPA agregat KPPN tahunan (format laporan ringkas satu baris KPPN) belum diterima oleh importer per satker. Jangan memaksakan workbook tersebut ke skema satker karena tingkat agregasinya berbeda. Gunakan hanya workbook per satker untuk alur impor ini.
