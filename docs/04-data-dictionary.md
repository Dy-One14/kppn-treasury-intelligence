# Data Dictionary v0.1

**Status:** Kamus data konseptual untuk SRS. Bukan skema database fisik.  
**Aturan:** Data operasional tidak dicantumkan dalam dokumen ini.

## 1. Konvensi dan siklus data

Setiap data yang ditampilkan harus memiliki sumber, periode, definisi, dan status validasi. Identitas kode, format periode, daftar indikator, rumus, pemilik data, dan retensi adalah **TBD** sampai disahkan pemilik data.

Status minimum yang diusulkan: \`Draft\`, \`In Review\`, \`Validated\`, dan \`Rejected\`. Status \`Published\` untuk publikasi akan dikonfirmasi dalam kebijakan operasional; status tersebut tidak boleh disamakan dengan \`Validated\` tanpa persetujuan.

## 2. Entitas konseptual

| Entitas | Tujuan | Klasifikasi default | Catatan |
| --- | --- | --- | --- |
| IndicatorDefinition | Definisi, rumus, satuan, dan cakupan indikator | Internal | Metadata yang disetujui dapat dipublikasikan; kebijakan detail TBD. |
| IndicatorObservation | Nilai indikator pada periode dan wilayah | Internal | Dapat menjadi publik setelah validasi dan persetujuan publikasi. |
| DataSource | Asal data, pemilik, metode perolehan | Internal | Tidak boleh mengandung credential. |
| ValidationRecord | Hasil pemeriksaan dan keputusan validasi | Internal | Menyimpan alasan/status, bukan data sensitif berlebih. |
| Report | Metadata laporan dan lokasi berkas | Berdasarkan klasifikasi laporan | Akses berkas mengikuti classification. |
| GeographicArea | Wilayah kerja dan kode resmi | Public | Kode standar rujukan TBD. |
| AuditEvent | Jejak tindakan keamanan/operasional | Internal terbatas | Retensi dan akses TBD. |

## 3. Elemen data inti

| ID | Elemen | Tipe konseptual | Wajib | Definisi / aturan |
| --- | --- | --- | --- | --- |
| DD-001 | indicator_id | Identifier | Ya | Pengenal unik indikator; format TBD. |
| DD-002 | indicator_name | Teks | Ya | Nama indikator yang disetujui pemilik data. |
| DD-003 | indicator_definition | Teks terstruktur | Ya | Definisi bisnis indikator, termasuk cakupan dan pengecualian. |
| DD-004 | formula_reference | Teks/URL internal | Ya | Rumus atau referensi perhitungan yang disetujui; isi rumus TBD per indikator. |
| DD-005 | unit_of_measure | Kode/teks | Ya | Satuan nilai, misalnya rupiah atau persentase, sesuai definisi indikator. |
| DD-006 | observation_value | Numerik | Ya untuk observasi | Nilai hasil data sumber/perhitungan; presisi dan batas validasi TBD. |
| DD-007 | period_type | Kode | Ya | Jenis periode (misalnya bulanan/tahunan); daftar resmi TBD. |
| DD-008 | period_start | Tanggal | Ya | Awal periode pelaporan dengan zona/format TBD. |
| DD-009 | period_end | Tanggal | Ya | Akhir periode pelaporan. |
| DD-010 | geographic_area_id | Identifier | Ya bila berbasis wilayah | Pengenal wilayah Kota Lubuk Linggau, Kab. Musi Rawas, atau Kab. Musi Rawas Utara; kode resmi TBD. |
| DD-011 | classification | Enum | Ya | Nilai minimum \`Public\` atau \`Internal\`; klasifikasi lain dan aturan perubahan TBD. |
| DD-012 | validation_status | Enum | Ya | \`Draft\`, \`In Review\`, \`Validated\`, atau \`Rejected\`; kondisi publikasi TBD. |
| DD-013 | source_id | Identifier | Ya | Referensi ke metadata sumber resmi/diizinkan. |
| DD-014 | source_name | Teks | Ya | Nama sumber data yang dapat ditampilkan sesuai klasifikasi. |
| DD-015 | source_reference | Teks/URL | Ya | Rujukan dokumen, dataset, atau proses asal; pembukaan untuk publik TBD. |
| DD-016 | data_owner | Identifier/teks | Ya | Unit/pihak penanggung jawab data; daftar otoritatif TBD. |
| DD-017 | collected_at | Datetime | Should | Waktu data diperoleh/dimuat bila tersedia. |
| DD-018 | validated_at | Datetime | Ya jika Validated | Waktu keputusan validasi. |
| DD-019 | validation_note | Teks | Should | Ringkasan alasan/catatan; pembatasan isi sensitif berlaku. |
| DD-020 | report_id | Identifier | Ya untuk laporan | Pengenal laporan unik; format TBD. |
| DD-021 | report_title | Teks | Ya untuk laporan | Judul laporan yang disetujui. |
| DD-022 | report_period | Periode | Ya untuk laporan periodik | Periode yang dicakup laporan. |
| DD-023 | published_at | Datetime | Ya jika dipublikasikan | Waktu laporan tersedia sesuai kanal dan klasifikasi. |
| DD-024 | is_demo_data | Boolean | Ya | Penanda wajib; \`true\` selalu menghasilkan label demonstrasi di UI dan ekspor. |

## 4. Kebutuhan tata kelola data

| ID | Deskripsi | Prioritas | Acceptance criteria |
| --- | --- | --- | --- |
| DG-001 | Observasi indikator tidak dapat diterbitkan tanpa DD-001 s.d. DD-016 yang relevan dan status validasi. | Must | Validasi menolak/mengarantina data yang tidak memiliki metadata wajib atau status validasi valid. |
| DG-002 | Setiap definisi indikator memiliki pemilik data dan referensi rumus. | Must | UI/API metadata menampilkan pemilik dan referensi; nilai tanpa referensi ditandai belum layak publikasi. |
| DG-003 | Klasifikasi data diterapkan sebelum penyajian dan ekspor. | Must | Pengujian menunjukkan Public Viewer hanya menerima data \`Public\` yang memenuhi aturan publikasi. |
| DG-004 | Perubahan data dan status validasi dapat ditelusuri sesuai kebijakan audit. | Must | Sistem merekam aktor bila tersedia, waktu, perubahan, dan hasil; retensi log TBD. |
| DG-005 | Data demonstrasi dipisahkan secara logis dan diberi label di semua keluaran. | Must | Uji impor/tampilan/ekspor memperlihatkan label demo konsisten dan demo tidak dicampur dalam agregat produksi tanpa penanda. |
| DG-006 | Retensi, penghapusan, arsip, dan prosedur koreksi data ditetapkan pemilik data. | TBD | Kebijakan tertulis disetujui sebelum data produksi pertama masuk. |

## 5. Referensi yang masih diperlukan

Kamus ini belum berisi definisi angka/rincian indikator APBN, IKPA, dan fiskal regional karena sumber metodologi resmi, versi, serta pemilik validasinya belum diserahkan. Referensi tersebut harus dilampirkan dan diberi versi sebelum indikator dimasukkan ke backlog implementasi.

