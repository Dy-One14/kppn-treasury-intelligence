# Security and Access Control v0.1

**Status:** Baseline kebutuhan keamanan; parameter implementasi mengikuti hasil audit hosting, kebijakan KPPN, dan persetujuan pengelola keamanan.

## 1. Prinsip

- Least privilege, deny by default, dan pemisahan data publik/internal.
- Pertahanan dilakukan di UI, API, akses berkas, dan query data; route guard di frontend tidak dianggap satu-satunya kontrol.
- Secret tidak disimpan dalam repository atau data dictionary.
- Akses SAKTI/SPAN tidak termasuk ruang lingkup tanpa otorisasi tertulis.

## 2. Matriks akses tingkat tinggi

| Kemampuan | Super Admin | Data Analyst | Internal Viewer | Public Viewer |
| --- | --- | --- | --- | --- |
| Melihat konten publik | Ya | Ya | Ya | Ya |
| Melihat konten internal yang diotorisasi | Ya* | Ya* | Ya* | Tidak |
| Mengajukan/memuat data | TBD | Ya* | Tidak | Tidak |
| Memvalidasi/mempublikasikan data | TBD | TBD | Tidak | Tidak |
| Mengelola pengguna/peran | Ya | Tidak | Tidak | Tidak |
| Melihat audit log | Ya* | TBD | Tidak | Tidak |

\`*\` berarti rinciannya bergantung pada klasifikasi dan matriks otorisasi yang belum disetujui. Hak tidak boleh diimplikasikan hanya dari nama peran.

## 3. Kebutuhan keamanan dan akses

| ID | Deskripsi | Prioritas | Acceptance criteria |
| --- | --- | --- | --- |
| SEC-001 | Semua endpoint dan berkas internal menerapkan otorisasi server-side berdasarkan identitas, peran, dan klasifikasi data. | Must | Uji negatif dengan Public Viewer dan pengguna tanpa hak menghasilkan penolakan tanpa metadata/isi internal. |
| SEC-002 | Autentikasi menggunakan mekanisme yang disetujui (akun lokal atau SSO/LDAP adalah TBD). | Must | Desain autentikasi, alur reset/provisioning, serta penyimpanan kredensial direview dan disetujui sebelum implementasi. |
| SEC-003 | Kata sandi, MFA, masa sesi, lockout, dan recovery mengikuti kebijakan KPPN yang disetujui. | TBD | Parameter kebijakan terdokumentasi dan diuji setelah kebijakan diberikan; aplikasi tidak menetapkan nilai produksi secara sepihak. |
| SEC-004 | Secrets menggunakan environment variables/secret store dan tidak pernah ditulis ke repository, log, respons API, atau UI. | Must | Secret scan dan review konfigurasi lulus; contoh konfigurasi memakai placeholder. |
| SEC-005 | Seluruh komunikasi produksi menggunakan TLS dan header keamanan yang kompatibel dengan aplikasi/hosting. | Must | Konfigurasi produksi diverifikasi dengan TLS valid dan tidak ada konten campuran; daftar header final disetujui berdasarkan hosting. |
| SEC-006 | Input API dan impor data divalidasi, dibatasi, serta diproses aman terhadap injeksi dan unggahan berbahaya. | Must | Tes validasi mencakup input malformed, oversized, tipe berkas tidak diizinkan, dan payload injeksi umum; kegagalan aman dicatat. |
| SEC-007 | Event keamanan dan administrasi dicatat tanpa mengandung secret atau data personal/sensitif berlebih. | Must | Event minimum autentikasi, perubahan peran, akses ditolak, publikasi, dan operasi data dicatat dengan akses terbatas. |
| SEC-008 | Dependensi dan artefak build diperiksa untuk kerentanan sesuai proses yang disetujui. | Should | CI atau prosedur rilis menghasilkan laporan dependency scan; ambang temuan/rencana remediasi adalah TBD. |
| SEC-009 | Backup, pemulihan, RPO, RTO, dan retensi ditetapkan berdasarkan kemampuan hosting dan kebijakan data. | TBD | Runbook backup/restore dengan pemilik, frekuensi, enkripsi, lokasi, serta uji pemulihan disetujui sebelum go-live. |
| SEC-010 | Akses administratif dan perubahan konfigurasi produksi mengikuti approval dan audit trail. | Must | Runbook menetapkan pihak berwenang, bukti approval, pencatatan perubahan, dan prosedur rollback. |

## 4. Batasan keamanan yang belum dapat dinilai

Penilaian keamanan tidak dapat menyimpulkan konfigurasi WAF, firewall, patching OS, TLS termination, isolasi tenant, backup hosting, atau logging server sampai spesifikasi cPanel/VPS dan kebijakan operasional diterima.

