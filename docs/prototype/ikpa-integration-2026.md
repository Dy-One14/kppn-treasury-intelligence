# Integrasi data IKPA KPPN Lubuk Linggau

## Dataset yang terintegrasi

- Periode: 08 (Agustus) 2026.
- Sheet sumber: `Data`.
- Jumlah: 49 satker unik.
- Komponen: Revisi DIPA, Deviasi Halaman III DIPA, Penyerapan Anggaran, Belanja Kontraktual, Penyelesaian Tagihan, Pengelolaan UP dan TUP, Capaian Output.
- Kolom terpisah: Dispensasi SPM (Pengurangan) dan Nilai Akhir.
- `Nilai Akhir` disalin apa adanya dan tidak direkonstruksi dari rata-rata komponen.

## Struktur hasil

- `data/public/ikpa_scores.csv`: 343 observasi (49 satker × 7 indikator) dalam format long.
- `data/public/ikpa_satker_2026.csv`: satu baris per satker, termasuk Nilai Akhir dan dispensasi.
- `data/public/dataset_metadata.csv`: metadata klasifikasi dan provenance.
- `data/public/ikpa_archive_register.csv`: register sumber 2022–2026.

Kode BA dan kode satker diperlakukan sebagai string agar nol di depan tidak hilang. Nilai koma desimal dikonversi menjadi numerik. Tidak ada rumus/bobot IKPA yang dihitung ulang.

## Arsip 2022–2025

Empat workbook yang diterima hanya memiliki dua kolom pada sheet `Sheet1` dan berisi identitas laporan/kode KPPN. Tidak ditemukan tabel nilai indikator. Arsip tersebut dicatat, tetapi tidak dibuat menjadi seri numerik dan tidak digabungkan ke grafik tren.

## Interpretasi

Statistik indikator adalah rata-rata deskriptif antar-satker. Ambang 80 di halaman hanya penanda analitis untuk membantu peninjauan, bukan kategori atau ambang resmi IKPA. Karena data hanya satu periode, analisis penurunan antarb ulan belum dapat dihitung secara sah.

## Governance

Klasifikasi `PUBLIC` mengikuti konfirmasi izin publikasi dari pengirim. `Validated` menunjukkan validasi teknis atas struktur, kelengkapan, keunikan kode satker, periode, dan rentang nilai; bukan audit independen terhadap sistem sumber. Metadata menampilkan file sumber, periode, dan keterbatasan data historis.
