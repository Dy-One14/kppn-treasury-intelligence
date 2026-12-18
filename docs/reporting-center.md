# Reporting Center

## Ruang lingkup

- Laporan Eksekutif (Gabungan): ringkasan APBN, IKPA, dan fiskal regional.
- Monitoring APBN: pagu, realisasi, sisa anggaran, dan persentase realisasi.
- IKPA Intelligence: tabel satker dan indikator yang tersedia pada sumber publik.
- Fiskal Regional: rincian komponen fiskal per wilayah dan periode.

## Keluaran

- XLSX: sheet Ringkasan, rincian setiap modul, dan Metadata Sumber. Seluruh baris terfilter disertakan.
- PDF: dokumen lanskap berisi tabel ringkas dan metadata; maksimum 35 baris per tabel. XLSX adalah keluaran untuk rincian lengkap.

## Tata kelola

Klasifikasi laporan menggunakan klasifikasi paling ketat dari seluruh dataset yang dipakai. Ekspor mode publik hanya diizinkan jika semua dataset PUBLIC, Validated, dan Published. Laporan yang mengandung SIMULATED tetap dapat dibuat untuk analisis internal, tetapi ditandai dan tidak boleh disajikan sebagai laporan resmi.

## Riwayat

Jika GitHub storage tersedia melalui `GITHUB_TOKEN`, `GITHUB_REPOSITORY`, dan `GITHUB_DATA_BRANCH`, metadata dan file PDF/XLSX disimpan sebagai JSON pada folder `reports/` di branch data repository privat dan dapat diunduh kembali. Tanpa konfigurasi tersebut, penyimpanan persisten tidak aktif. Setiap payload dibatasi maksimal 900 KB.
