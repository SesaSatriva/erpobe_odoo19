# Audit dan Perbaikan Klasifikasi CPL — Empat Program Studi

## Status

**BERHASIL DENGAN CATATAN.** Klasifikasi dan perbaikan sumber sudah disiapkan.
Database yang berisi record telah diperiksa secara read-only, tetapi pembaruan
database, backup, upgrade modul, dan verifikasi antarmuka belum dijalankan
karena tidak ada proses Odoo aktif dan izin untuk mengubah `erpobe_install`
belum dikonfirmasi. Satu CPL Teknik Manufaktur tetap `lainnya` dan ditandai
untuk validasi akademik.

## Temuan dan akar masalah

- Field `erpobe.akademik.cpl.jenis_cpl` adalah selection dengan nilai teknis
  `sikap`, `pengetahuan`, `keterampilan_umum`, `keterampilan_khusus`, dan
  `lainnya`. XML list/form menampilkan field; search view mengizinkan filter
  dan grouping berdasarkan jenis.
- Model sebelumnya memberi nilai default `lainnya`.
- Importer kurikulum membaca kolom Kategori ke `indikator_capaian`, tetapi
  tidak mengisi `jenis_cpl`. Record baru karena itu menggunakan nilai default;
  upsert importer juga tidak mengubah jenis record lama.
- Wizard impor/ekspor CPL tidak memasukkan kolom jenis. Data impor manual baru
  juga tidak memiliki klasifikasi eksplisit.
- Ada migrasi versi terdahulu yang mengklasifikasikan lewat regex kata kunci.
  Aturan heuristik tersebut tidak menghilangkan akar masalah importer dan tidak
  menjamin data hasil impor berikutnya tetap terklasifikasi.
- Tidak ditemukan compute, create/write override, atau seeder resmi yang
  memaksa `jenis_cpl` menjadi `lainnya`.

## Database dan baseline read-only

PostgreSQL lokal memiliki database `erpobe_install`, `erpobe_testing`,
`erpobe_unittest`, serta beberapa database uji bernama `erpobe_test_*`.
Tidak ada proses Odoo atau koneksi Odoo aktif saat audit, sehingga database
aktif yang sedang dipakai aplikasi **tidak dapat dipastikan**. Database
`erpobe_install` berisi modul `erpobe` versi `19.0.2.12.0` berstatus installed;
database ini hanya dibaca, tidak diubah. Tidak ada operasi pada database `obe`.

Pada `erpobe_install`, ditemukan 36 CPL resmi:

| Program Studi | Jumlah | Saat ini `lainnya` |
|---|---:|---:|
| Teknik Industri | 11 | 11 |
| Teknik Elektro | 8 | 8 |
| Teknik Manufaktur | 8 | 8 |
| Teknik Sipil | 9 | 9 |
| **Total** | **36** | **36** |

Kode, nama, deskripsi, kategori sumber kurikulum, dan prodi cocok dengan isi
dokumen sumber di bagian berikut. Audit ini tidak mengubah record.

## Hasil klasifikasi

Kode kategori tersimpan: `Sikap` = `sikap`, `Pengetahuan` = `pengetahuan`,
`Keterampilan Umum` = `keterampilan_umum`, `Keterampilan Khusus` =
`keterampilan_khusus`, dan `Lainnya` = `lainnya`.

| Program Studi | Jumlah CPL | Sikap | Pengetahuan | Keterampilan Umum | Keterampilan Khusus | Lainnya |
|---|---:|---:|---:|---:|---:|---:|
| Teknik Industri | 11 | 1 | 1 | 4 | 5 | 0 |
| Teknik Elektro | 8 | 1 | 1 | 2 | 4 | 0 |
| Teknik Manufaktur | 8 | 1 | 1 | 1 | 4 | 1 |
| Teknik Sipil | 9 | 1 | 1 | 3 | 4 | 0 |
| **Total** | **36** | **4** | **4** | **10** | **17** | **1** |

### Daftar CPL terklasifikasi

| Prodi | Kode | Nama CPL | Jenis rekomendasi |
|---|---|---|---|
| Teknik Industri | CPL-1 | Pengetahuan Matematika, Sains & Keteknikindustrian | Pengetahuan |
| Teknik Industri | CPL-2 | Perancangan Sistem Terintegrasi Multi-Aspek | Keterampilan Khusus |
| Teknik Industri | CPL-3 | Eksperimen & Analisis Data Keteknikindustrian | Keterampilan Khusus |
| Teknik Industri | CPL-4 | Penyelesaian Masalah Kompleks Teknik Industri | Keterampilan Khusus |
| Teknik Industri | CPL-5 | Metode & Peralatan Teknik Modern | Keterampilan Khusus |
| Teknik Industri | CPL-6 | Komunikasi Efektif Lisan & Tulisan | Keterampilan Umum |
| Teknik Industri | CPL-7 | Manajemen Tugas & Evaluasi Batasan | Keterampilan Umum |
| Teknik Industri | CPL-8 | Kerjasama Tim Multidisiplin & Multibudaya | Keterampilan Umum |
| Teknik Industri | CPL-9 | Tanggung Jawab Sosial & Etika Profesi | Sikap |
| Teknik Industri | CPL-10 | Pembelajaran Sepanjang Hayat & Isu Terkini | Keterampilan Umum |
| Teknik Industri | CPL-11 | Sistem Pengembangan Produk Industri Kreatif | Keterampilan Khusus |
| Teknik Elektro | CPL-1 | Takwa, Etika Profesi & Keberlanjutan | Sikap |
| Teknik Elektro | CPL-2 | Matematika, Sains Dasar & Teknik Elektro | Pengetahuan |
| Teknik Elektro | CPL-3 | Kerjasama Tim & Pembelajaran Sepanjang Hayat | Keterampilan Umum |
| Teknik Elektro | CPL-4 | Eksperimen, Analisis Data & Kesimpulan Teknik | Keterampilan Khusus |
| Teknik Elektro | CPL-5 | Metode & Piranti Teknik Modern | Keterampilan Khusus |
| Teknik Elektro | CPL-6 | Komunikasi Teknis Efektif | Keterampilan Umum |
| Teknik Elektro | CPL-7 | Desain Sistem Elektro Cerdas & Ramah Lingkungan | Keterampilan Khusus |
| Teknik Elektro | CPL-8 | Manajemen Proyek & Technopreneurship | Keterampilan Khusus |
| Teknik Manufaktur | CPL-1 | Sikap, Etika Profesi & Tanggung Jawab Warga Negara | Sikap |
| Teknik Manufaktur | CPL-2 | Pengetahuan Sains Dasar & Teknik Manufaktur | Pengetahuan |
| Teknik Manufaktur | CPL-3 | Keterampilan Perancangan Produk & Proses | Keterampilan Khusus |
| Teknik Manufaktur | CPL-4 | Pemesinan, Fabrikasi & Teknologi Manufaktur | Keterampilan Khusus |
| Teknik Manufaktur | CPL-5 | Otomasi Industri & Sistem Manufaktur | Keterampilan Khusus |
| Teknik Manufaktur | CPL-6 | Manajemen Produksi & Kualitas | Keterampilan Khusus |
| Teknik Manufaktur | CPL-7 | Komunikasi Teknis & Kerjasama Tim | Keterampilan Umum |
| Teknik Manufaktur | CPL-8 | Penelitian, Inovasi & Pembelajaran Sepanjang Hayat | Lainnya — tinjau |
| Teknik Sipil | CPL-1 | Sikap, Etika Profesional, dan Tanggung Jawab Sosial | Sikap |
| Teknik Sipil | CPL-2 | Matematika, Sains, dan Prinsip Rekayasa | Pengetahuan |
| Teknik Sipil | CPL-3 | Desain Infrastruktur Berkelanjutan | Keterampilan Khusus |
| Teknik Sipil | CPL-4 | Eksperimen, Analisis Data, dan Teknologi Mutakhir | Keterampilan Khusus |
| Teknik Sipil | CPL-5 | Kolaborasi Multidisiplin dan Multikultural | Keterampilan Umum |
| Teknik Sipil | CPL-6 | Manajemen Proyek Berkelanjutan | Keterampilan Khusus |
| Teknik Sipil | CPL-7 | Komunikasi Teknis | Keterampilan Umum |
| Teknik Sipil | CPL-8 | Inovasi, Kreativitas, dan Kewirausahaan | Keterampilan Khusus |
| Teknik Sipil | CPL-9 | Pembelajaran Sepanjang Hayat & Respons Global | Keterampilan Umum |

### Catatan keputusan klasifikasi

- **Teknik Elektro CPL-4:** label sumber menggabungkan Pengetahuan dan
  Keterampilan. Pernyataan utamanya adalah merancang/menjalankan eksperimen,
  menganalisis data, dan menarik kesimpulan teknik; kompetensi penerapan
  metode teknik dipetakan ke Keterampilan Khusus.
- **Teknik Elektro CPL-5:** label sumber menyebut Keterampilan Umum, tetapi
  deskripsi secara eksplisit menerapkan prinsip rekayasa, metode, dan piranti
  modern untuk masalah teknik elektro; substansi teknis spesifik menjadi dasar
  pemetaan ke Keterampilan Khusus.
- **Teknik Elektro CPL-3, Teknik Industri CPL-10, dan Teknik Sipil CPL-9:**
  deskripsi memuat pembelajaran sepanjang hayat bersama atribut lain. Unsur
  utama yang dinyatakan adalah kolaborasi/adaptasi/pembelajaran berkelanjutan,
  sehingga dikelompokkan sebagai Keterampilan Umum.
- **Teknik Manufaktur CPL-8 — perlu validasi:** capaian menggabungkan
  eksperimen dan analisis data, penggunaan TI, adaptasi inovasi manufaktur,
  pembelajaran sepanjang hayat, serta kewirausahaan. Tidak ada satu kompetensi
  utama yang cukup dominan untuk memilih Keterampilan Umum atau Keterampilan
  Khusus tanpa keputusan akademik tambahan. Record dipertahankan sebagai
  `lainnya`; tidak dibuat klasifikasi yang tidak berdasar.

## Perubahan implementasi

- Importer kurikulum kini memakai pemetaan eksplisit per pasangan prodi/kode,
  memvalidasi bahwa himpunan kode dari dokumen tepat cocok dengan peta, dan
  menulis `jenis_cpl` bersama upsert record yang sudah ada.
- Kode CPL baru yang belum ditelaah menimbulkan `ValidationError`, bukan
  kembali diam-diam ke `lainnya`.
- Default `lainnya` dihapus dari field model. Jenis CPL harus diisi ketika
  membuat record baru.
- Wizard impor/ekspor CPL menyertakan kolom jenis wajib, sehingga round trip
  data mempertahankan klasifikasi.
- Migrasi versi `19.0.2.13.0` hanya memperbarui kolom `jenis_cpl` untuk 36
  pasangan prodi/kode yang divalidasi. Migrasi gagal jika record hilang,
  duplikat, atau berisi klasifikasi non-default yang bertentangan; tidak
  membuat/menghapus record dan tidak mengubah kode, nama, deskripsi, bobot,
  relasi, atau prodi. Tidak ada `commit()` manual.
- Tampilan XML tidak diubah: jenis CPL sudah tersedia pada form/list, serta
  search filter dan group-by.

## Perlindungan data dan batas verifikasi

| Pemeriksaan | Hasil |
|---|---|
| Pembacaan database target | PASS — `SELECT` saja pada `erpobe_install` |
| Perubahan kode/nama/deskripsi/bobot/relasi/prodi | Tidak dilakukan pada database |
| Backup database | Belum dilakukan; wajib sebelum upgrade database target |
| Upgrade/migrasi dan hasil database permanen | Belum dijalankan; menunggu konfirmasi database target |
| Tampilan Odoo dan browser | Belum diuji; tidak ada proses Odoo aktif |
| Import ulang / upgrade | Kode dibuat idempotent dan memiliki test, tetapi upgrade nyata belum dijalankan |
| CPL ambigu | Teknik Manufaktur CPL-8 tetap `lainnya` dan dicatat untuk tinjauan |

File Python/XML yang berubah:

- `models/akademik_cpl.py`
- `models/cpl_classification.py` (baru)
- `models/official_curriculum.py`
- `wizard/import_cpl.py`
- `migrations/19.0.2.13.0/post-migration.py` (baru)
- `tests/test_official_curriculum.py`
- `tests/test_import_export.py`
- `tests/test_faculty_scope.py`
- `tests/test_rps_versioning.py`
- `tests/test_weight_validation.py`
- `tests/test_triton_workflows.py`
- `__manifest__.py`

Tidak ada file XML yang berubah.

Sumber akademik: dokumen kurikulum Teknik Industri, Teknik Elektro, Teknik
Manufaktur, dan Teknik Sipil di direktori [`kurikulum`](./kurikulum/).
