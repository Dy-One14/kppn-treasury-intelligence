# Software Requirements Specification (SRS) v0.1

**Produk:** KPPN Treasury Intelligence  
**Instansi:** KPPN Lubuk Linggau, Direktorat Jenderal Perbendaharaan  
**Status:** Draft untuk penelaahan; bukan persetujuan implementasi  
**Tanggal:** 4 Desember 2026 (WIB)

## 1. Tujuan dan ruang lingkup

KPPN Treasury Intelligence adalah aplikasi web untuk menyajikan pemantauan pelaksanaan APBN, indikator IKPA, dan fiskal regional bagi Kota Lubuk Linggau, Kabupaten Musi Rawas, serta Kabupaten Musi Rawas Utara. MVP mencakup Executive Dashboard, Monitoring APBN, IKPA Intelligence, Regional Fiscal Monitoring, dan Reporting Center.

Aplikasi tidak mengakses SAKTI, SPAN, maupun sistem internal lain tanpa otorisasi resmi. Data demonstrasi, bila kelak digunakan untuk uji antarmuka, harus diberi label jelas dan tidak boleh menyerupai data operasional.

## 2. Pemangku kepentingan dan peran

| Peran | Maksud penggunaan | Cakupan awal |
| --- | --- | --- |
| Super Admin | Administrasi akses dan pengaturan yang disetujui | seluruh fungsi administrasi; data sesuai otorisasi |
| Data Analyst | Menyiapkan, memvalidasi, dan menganalisis data internal | data internal yang diotorisasi |
| Internal Viewer | Membaca analitik dan laporan internal | tampilan/ekspor internal yang diotorisasi |
| Public Viewer | Mengakses informasi yang dinyatakan publik | hanya konten/dataset publik |

Matriks kewenangan detail, SSO, serta mekanisme persetujuan akun adalah **TBD**.

## 3. Definisi prioritas

| Prioritas | Arti |
| --- | --- |
| Must | Diperlukan agar MVP dapat diterima. |
| Should | Penting, tetapi dapat dijadwalkan setelah MVP bila diperlukan. |
| Could | Nilai tambah, tidak menjadi syarat rilis MVP. |
| TBD | Prioritas belum dapat diputuskan oleh pemilik bisnis. |

## 4. Kebutuhan fungsional

| ID | Deskripsi | Prioritas | Acceptance criteria |
| --- | --- | --- | --- |
| FR-001 | Sistem menyediakan halaman ringkasan eksekutif untuk KPI yang telah disetujui. | Must | Pengguna berwenang melihat KPI beserta nilai, periode, satuan, sumber, dan status validasinya; data tidak tersedia ditampilkan sebagai tidak tersedia, bukan nol. |
| FR-002 | Dashboard mendukung filter periode dan wilayah kerja sesuai data yang diizinkan. | Must | Perubahan filter memperbarui semua visual relevan; kombinasi filter aktif tampak jelas; hasil di luar kewenangan tidak ditampilkan. |
| FR-003 | Sistem menyajikan Monitoring APBN berbasis indikator dengan definisi dan rumus terdokumentasi. | Must | Setiap indikator menunjukkan definisi, rumus/metadata perhitungan, periode, sumber, status validasi, dan waktu pembaruan bila tersedia. |
| FR-004 | Sistem menyajikan IKPA Intelligence berdasarkan indikator serta metodologi yang disetujui pemilik data. | Must | Nilai IKPA/komponennya hanya ditampilkan jika definisi, periode, dan status validasi tersedia; indikator/metodologi belum disetujui diberi status TBD atau tidak diterbitkan. |
| FR-005 | Sistem menyajikan Regional Fiscal Monitoring untuk tiga wilayah kerja yang telah ditentukan. | Must | Pengguna dapat membandingkan Kota Lubuk Linggau, Kabupaten Musi Rawas, dan Kabupaten Musi Rawas Utara pada indikator yang memiliki cakupan wilayah. |
| FR-006 | Sistem menyediakan visualisasi interaktif yang dapat diakses melalui keyboard dan memiliki alternatif tekstual. | Must | Grafik menyediakan judul, label/tooltip bermakna, ringkasan tabel atau teks, serta tidak menjadi satu-satunya cara memperoleh nilai indikator. |
| FR-007 | Sistem menyediakan Reporting Center untuk menemukan, melihat, dan mengunduh laporan yang telah dipublikasikan. | Must | Laporan dapat difilter minimal menurut modul, periode, wilayah bila relevan, dan klasifikasi akses; tautan unduh tak diizinkan ditolak. |
| FR-008 | Sistem mencatat metadata asal data: sumber, periode, definisi, pemilik, waktu pemuatan bila ada, dan status validasi. | Must | Setiap rekaman/indikator dapat ditelusuri ke metadata tersebut; metadata yang belum ada ditampilkan sebagai TBD dan tidak dianggap tervalidasi. |
| FR-009 | Sistem memisahkan konten dan data publik dari internal pada lapisan akses dan publikasi. | Must | Public Viewer tidak dapat melihat, mencari, menebak URL, atau mengunduh data/laporan internal; pengujian akses negatif lulus. |
| FR-010 | Super Admin dapat mengelola akun pengguna dan menetapkan peran sesuai matriks disetujui. | Must | Hanya Super Admin berwenang melakukan perubahan peran; perubahan menghasilkan audit log; aturan sesi adalah TBD. |
| FR-011 | Data Analyst dapat mengajukan atau memuat data melalui jalur resmi yang disetujui. | Should | Sistem memvalidasi format dan metadata wajib, menolak input tidak valid dengan pesan aman, serta mencatat status penerimaan; format/jalur resmi adalah TBD. |
| FR-012 | Sistem mendukung alur status validasi data. | Must | Nilai berstatus minimal Draft, In Review, Validated, atau Rejected; hanya status yang diizinkan kebijakan publikasi dapat muncul bagi Public Viewer. |
| FR-013 | Sistem menampilkan penanda data demonstrasi pada seluruh area tampilan dan ekspor yang memakainya. | Must | Penanda terlihat tanpa interaksi tambahan dan ikut tercantum pada file ekspor; data demo tidak tercampur sebagai data operasional tervalidasi. |
| FR-014 | Sistem mencatat peristiwa audit untuk autentikasi, administrasi akses, publikasi, dan operasi data yang ditentukan kebijakan. | Must | Catatan memuat aktor bila tersedia, waktu, aksi, objek, hasil, dan konteks minimal yang disetujui; isi sensitif tidak dicatat mentah. |
| FR-015 | Sistem memberikan status, pesan kesalahan, dan halaman akses ditolak yang jelas tanpa membocorkan detail teknis atau data internal. | Must | Skenario kesalahan umum diuji; respons tidak memuat stack trace, kredensial, atau detail data yang tidak berhak diakses. |

## 5. Kebutuhan nonfungsional

| ID | Deskripsi | Prioritas | Acceptance criteria |
| --- | --- | --- | --- |
| NFR-001 | Antarmuka menggunakan Next.js, React, TypeScript, Tailwind CSS, dan Apache ECharts. | Must | Artefak frontend dan pipeline build membuktikan penggunaan teknologi tersebut; setiap pengecualian mendapat persetujuan arsitektur tertulis. |
| NFR-002 | Backend dan basis data dipilih hanya setelah audit infrastruktur cPanel selesai. | Must | Tidak ada implementasi backend/database produksi sebelum ADR pilihan backend, database, dan deployment disetujui. |
| NFR-003 | Antarmuka responsif untuk layar desktop dan perangkat bergerak pada ukuran target yang disepakati. | Must | Uji pada breakpoint yang disetujui tidak menimbulkan konten penting terpotong atau tindakan penting tidak dapat dilakukan. |
| NFR-004 | Aplikasi memenuhi baseline aksesibilitas yang akan diputuskan (target awal: WCAG 2.2 AA, TBD persetujuan). | Should | Audit otomatis dan uji keyboard tidak menemukan pelanggaran kritis pada alur MVP; pengecualian terdokumentasi dan disetujui. |
| NFR-005 | Ambang kinerja dan ketersediaan ditetapkan berdasarkan kapasitas hosting dan volume data. | TBD | Target kuantitatif dicatat dan diuji setelah kapasitas hosting tersedia. |
| NFR-006 | Semua konfigurasi rahasia menggunakan environment variables atau secret manager yang disetujui. | Must | Pemindaian repository tidak menemukan kredensial; konfigurasi contoh hanya berisi placeholder; prosedur rotasi terdokumentasi. |
| NFR-007 | Sistem mempunyai observabilitas proporsional: log aplikasi, error tracking, dan metrik kesehatan sesuai kemampuan hosting. | Should | Daftar event, retensi, lokasi log, akses log, dan langkah respons insiden disetujui sebelum go-live. |
| NFR-008 | Bahasa UI utama adalah Bahasa Indonesia; kebutuhan bahasa tambahan adalah TBD. | Must | Semua teks alur MVP yang disediakan aplikasi menggunakan Bahasa Indonesia yang konsisten, kecuali istilah teknis yang disetujui. |

## 6. Batasan dan asumsi yang tidak disetujui

- Target produksi adalah domain resmi KPPN pada hosting yang akan disetujui.
- Laravel API, FastAPI, MySQL/MariaDB, dan PostgreSQL adalah opsi, bukan keputusan.
- Tidak ada skema database fisik, endpoint, integrasi eksternal, nilai KPI, atau frekuensi pembaruan yang disetujui pada v0.1.
- Hak cipta/penggunaan logo dan pedoman identitas visual Kementerian Keuangan harus dikonfirmasi sebelum penerapan aset merek.

## 7. Kriteria penerimaan MVP tingkat produk

MVP hanya dapat diajukan untuk penerimaan bila seluruh kebutuhan Must relevan diuji, keputusan infrastruktur disetujui, pengujian keamanan dan akses berbasis peran lulus, serta pemilik data menyetujui indikator yang diterbitkan. Kriteria angka performa, RTO/RPO, dan persetujuan go-live adalah **TBD**.

