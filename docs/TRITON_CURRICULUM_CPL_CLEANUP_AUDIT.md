# Audit Fixture Kurikulum dan CPL TRITON

## Status dan ruang lingkup

**Status:** audit read-only selesai; cleanup database belum dilakukan dan menunggu
review serta persetujuan eksplisit.

**Database yang diperiksa:** `erpobe_install`  
**Modul:** `erpobe`, status `installed`, versi `19.0.2.12.0`  
**Parameter aktual:** `erpobe.fixture.seed_enabled=True`;
`erpobe.fixture.academic_history_initialized=True`

Seluruh pemeriksaan database dalam audit ini menggunakan `SELECT`. Tidak ada
record, konfigurasi, atau file database yang dihapus/diubah, dan backup belum
dibuat. Perbaikan sumber seeder di workspace sudah disiapkan terpisah; tidak ada
install, upgrade, restart Odoo, atau seeding yang dijalankan.

## Kesimpulan utama

Klasifikasi tidak hanya mengandalkan pola kode:

- Kurikulum kandidat fixture mempunyai XML ID `fixture_curriculum_*`, marker
  provenance `erpobe.akademik.fixture.source`, tahun 2022, dan nama eksplisit
  "Kurikulum Fixture". Empat kurikulum ini tidak mempunyai mata kuliah, tetapi
  masing-masing masih direferensikan oleh 60 mahasiswa fixture.
- CPL kandidat fixture mempunyai XML ID `fixture_cpl_*`, provenance `dummy`,
  nama placeholder "Capaian Pembelajaran NN", dan tidak memiliki relasi
  operasional yang diperiksa.
- Kurikulum resmi `KUR-2025` dan CPL `CPL-1...` memiliki provenance `official`
  dan sesuai jumlah/isi CPL di dokumen sumber tiap program studi. Seluruh
  pemetaan dan penggunaan nilai/KHS yang tercatat merujuk ke CPL resmi.
- Tidak ditemukan pemetaan CPL–MK atau CPL–CPMK lintas program studi. Tidak
  ditemukan mata kuliah pada kurikulum `SIM-*`.

### Ringkasan per program studi

| Program studi | Kurikulum resmi | CPL resmi | Kurikulum fixture | CPL fixture | Relasi mahasiswa ke kurikulum fixture yang harus dilepas | Status audit |
|---|---:|---:|---:|---:|---:|---|
| Teknik Industri | 1 | 11 | 1 | 10 | 60 | Tidak ada pemetaan/hasil operasional yang merujuk CPL fixture; relasi mahasiswa perlu keputusan sebelum cleanup |
| Teknik Elektro | 1 | 8 | 1 | 8 | 60 | Tidak ada pemetaan/hasil operasional yang merujuk CPL fixture; relasi mahasiswa perlu keputusan sebelum cleanup |
| Teknik Manufaktur | 1 | 8 | 1 | 12 | 60 | Tidak ada pemetaan/hasil operasional yang merujuk CPL fixture; relasi mahasiswa perlu keputusan sebelum cleanup |
| Teknik Sipil | 1 | 9 | 1 | 10 | 60 | Tidak ada pemetaan/hasil operasional yang merujuk CPL fixture; relasi mahasiswa perlu keputusan sebelum cleanup |
| **Total** | **4** | **36** | **4** | **40** | **240** | **Belum dihapus** |

Angka "relasi mahasiswa" adalah relasi FK yang saat ini mencegah penghapusan
kurikulum fixture. Pemeriksaan menunjukkan semua 240 mahasiswa tersebut memiliki
NIM `SIM...` dan provenance fixture. Tidak ada mahasiswa yang dihapus atau
diusulkan untuk dihapus. Atas keputusan pengguna, setiap mahasiswa akan
dipindahkan ke `KUR-2025` resmi pada prodi yang sama. Pengguna secara eksplisit
menerima bahwa tahun mulai kurikulum 2025 berbeda dari angkatan fixture 2022.

## Daftar kurikulum

Setiap record memiliki satu marker provenance. XML ID fixture ada satu per
kurikulum; kurikulum resmi hasil importer tidak memiliki XML ID.

| Program studi | ID | Kode | Nama | Asal/provenance | MK terkait | Mahasiswa terkait | XML ID | Marker sumber |
|---|---:|---|---|---|---:|---:|---:|---:|
| Teknik Industri | 1 | `SIM-IN-2022` | Kurikulum Fixture Teknik Industri Angkatan 2022 | `mixed`, dibuat `_ensure_program` seeder fixture | 0 | 60 fixture | `fixture_curriculum_ti_2022` | 1 |
| Teknik Industri | 6 | `KUR-2025` | Kurikulum OBE 2025 | `official`, importer dokumen resmi | 64 | 0 | — | 1 |
| Teknik Elektro | 2 | `SIM-EL-2022` | Kurikulum Fixture Teknik Elektro Angkatan 2022 | `mixed`, dibuat `_ensure_program` seeder fixture | 0 | 60 fixture | `fixture_curriculum_el_2022` | 1 |
| Teknik Elektro | 8 | `KUR-2025` | Kurikulum OBE 2025 | `official`, importer dokumen resmi | 62 | 0 | — | 1 |
| Teknik Manufaktur | 3 | `SIM-MF-2022` | Kurikulum Fixture Teknik Manufaktur Angkatan 2022 | `mixed`, dibuat `_ensure_program` seeder fixture | 0 | 60 fixture | `fixture_curriculum_mf_2022` | 1 |
| Teknik Manufaktur | 7 | `KUR-2025` | Kurikulum OBE 2025 | `official`, importer dokumen resmi | 55 | 0 | — | 1 |
| Teknik Sipil | 4 | `SIM-SI-2022` | Kurikulum Fixture Teknik Sipil Angkatan 2022 | `dummy`, dibuat `_ensure_program` seeder fixture | 0 | 60 fixture | `fixture_curriculum_si_2022` | 1 |
| Teknik Sipil | 5 | `KUR-2025` | Kurikulum OBE 2025 | `official`, importer dokumen resmi | 56 | 0 | — | 1 |

Relasi `mahasiswa.kurikulum_id` dan `matakuliah.kurikulum_id` memiliki FK
`RESTRICT`. Empat kurikulum fixture tidak memiliki relasi mata kuliah. Kurikulum
resmi memiliki total 237 mata kuliah (64, 62, 55, 56). Provenance mata kuliah
resmi terbagi `official`/`mixed` karena sebagian metadata pengajaran bersifat
simulasi; record mata kuliah tetap dipertahankan dan terikat ke `KUR-2025`.
Tidak ada record mata kuliah dengan XML ID `fixture_course_*` pada empat prodi.

## CPL fixture yang ditemukan

Semua CPL berikut memiliki provenance `dummy`, satu XML ID `fixture_cpl_*`, satu
marker sumber, dan **nol** relasi ke MK, CPMK, RPS, grade CPL, detail KHS CPL,
summary CPL, atau weight monitor. Nama record diambil langsung dari database.

| Program studi | ID | Kode | Nama | XML ID |
|---|---:|---|---|---|
| Teknik Industri | 1 | `IN-CPL-01` | Capaian Pembelajaran 01 | `fixture_cpl_ti_01` |
| Teknik Industri | 2 | `IN-CPL-02` | Capaian Pembelajaran 02 | `fixture_cpl_ti_02` |
| Teknik Industri | 3 | `IN-CPL-03` | Capaian Pembelajaran 03 | `fixture_cpl_ti_03` |
| Teknik Industri | 4 | `IN-CPL-04` | Capaian Pembelajaran 04 | `fixture_cpl_ti_04` |
| Teknik Industri | 5 | `IN-CPL-05` | Capaian Pembelajaran 05 | `fixture_cpl_ti_05` |
| Teknik Industri | 6 | `IN-CPL-06` | Capaian Pembelajaran 06 | `fixture_cpl_ti_06` |
| Teknik Industri | 7 | `IN-CPL-07` | Capaian Pembelajaran 07 | `fixture_cpl_ti_07` |
| Teknik Industri | 8 | `IN-CPL-08` | Capaian Pembelajaran 08 | `fixture_cpl_ti_08` |
| Teknik Industri | 9 | `IN-CPL-09` | Capaian Pembelajaran 09 | `fixture_cpl_ti_09` |
| Teknik Industri | 10 | `IN-CPL-10` | Capaian Pembelajaran 10 | `fixture_cpl_ti_10` |
| Teknik Elektro | 11 | `EL-CPL-01` | Capaian Pembelajaran 01 | `fixture_cpl_el_01` |
| Teknik Elektro | 12 | `EL-CPL-02` | Capaian Pembelajaran 02 | `fixture_cpl_el_02` |
| Teknik Elektro | 13 | `EL-CPL-03` | Capaian Pembelajaran 03 | `fixture_cpl_el_03` |
| Teknik Elektro | 14 | `EL-CPL-04` | Capaian Pembelajaran 04 | `fixture_cpl_el_04` |
| Teknik Elektro | 15 | `EL-CPL-05` | Capaian Pembelajaran 05 | `fixture_cpl_el_05` |
| Teknik Elektro | 16 | `EL-CPL-06` | Capaian Pembelajaran 06 | `fixture_cpl_el_06` |
| Teknik Elektro | 17 | `EL-CPL-07` | Capaian Pembelajaran 07 | `fixture_cpl_el_07` |
| Teknik Elektro | 18 | `EL-CPL-08` | Capaian Pembelajaran 08 | `fixture_cpl_el_08` |
| Teknik Manufaktur | 19 | `MF-CPL-01` | Capaian Pembelajaran 01 | `fixture_cpl_mf_01` |
| Teknik Manufaktur | 20 | `MF-CPL-02` | Capaian Pembelajaran 02 | `fixture_cpl_mf_02` |
| Teknik Manufaktur | 21 | `MF-CPL-03` | Capaian Pembelajaran 03 | `fixture_cpl_mf_03` |
| Teknik Manufaktur | 22 | `MF-CPL-04` | Capaian Pembelajaran 04 | `fixture_cpl_mf_04` |
| Teknik Manufaktur | 23 | `MF-CPL-05` | Capaian Pembelajaran 05 | `fixture_cpl_mf_05` |
| Teknik Manufaktur | 24 | `MF-CPL-06` | Capaian Pembelajaran 06 | `fixture_cpl_mf_06` |
| Teknik Manufaktur | 25 | `MF-CPL-07` | Capaian Pembelajaran 07 | `fixture_cpl_mf_07` |
| Teknik Manufaktur | 26 | `MF-CPL-08` | Capaian Pembelajaran 08 | `fixture_cpl_mf_08` |
| Teknik Manufaktur | 27 | `MF-CPL-09` | Capaian Pembelajaran 09 | `fixture_cpl_mf_09` |
| Teknik Manufaktur | 28 | `MF-CPL-10` | Capaian Pembelajaran 10 | `fixture_cpl_mf_10` |
| Teknik Manufaktur | 29 | `MF-CPL-11` | Capaian Pembelajaran 11 | `fixture_cpl_mf_11` |
| Teknik Manufaktur | 30 | `MF-CPL-12` | Capaian Pembelajaran 12 | `fixture_cpl_mf_12` |
| Teknik Sipil | 31 | `SI-CPL-01` | Capaian Pembelajaran 01 | `fixture_cpl_si_01` |
| Teknik Sipil | 32 | `SI-CPL-02` | Capaian Pembelajaran 02 | `fixture_cpl_si_02` |
| Teknik Sipil | 33 | `SI-CPL-03` | Capaian Pembelajaran 03 | `fixture_cpl_si_03` |
| Teknik Sipil | 34 | `SI-CPL-04` | Capaian Pembelajaran 04 | `fixture_cpl_si_04` |
| Teknik Sipil | 35 | `SI-CPL-05` | Capaian Pembelajaran 05 | `fixture_cpl_si_05` |
| Teknik Sipil | 36 | `SI-CPL-06` | Capaian Pembelajaran 06 | `fixture_cpl_si_06` |
| Teknik Sipil | 37 | `SI-CPL-07` | Capaian Pembelajaran 07 | `fixture_cpl_si_07` |
| Teknik Sipil | 38 | `SI-CPL-08` | Capaian Pembelajaran 08 | `fixture_cpl_si_08` |
| Teknik Sipil | 39 | `SI-CPL-09` | Capaian Pembelajaran 09 | `fixture_cpl_si_09` |
| Teknik Sipil | 40 | `SI-CPL-10` | Capaian Pembelajaran 10 | `fixture_cpl_si_10` |

## CPL resmi yang dipertahankan

Seluruh record di bawah memiliki provenance `official`, satu marker sumber, dan
tidak mempunyai XML ID fixture. Kolom relasi menunjukkan jumlah pemetaan MK,
pemetaan CPL–CPMK, grade CPL, dan detail KHS CPL; setiap record memiliki masing-
masing 60 grade CPL dan 480 detail KHS CPL.

| Prodi | ID | Kode | Nama resmi | MK map | CPL–CPMK map |
|---|---:|---|---|---:|---:|
| Elektro | 69 | `CPL-1` | Takwa, Etika Profesi & Keberlanjutan | 15 | 37 |
| Elektro | 70 | `CPL-2` | Matematika, Sains Dasar & Teknik Elektro | 13 | 39 |
| Elektro | 71 | `CPL-3` | Kerjasama Tim & Pembelajaran Sepanjang Hayat | 9 | 11 |
| Elektro | 72 | `CPL-4` | Eksperimen, Analisis Data & Kesimpulan Teknik | 13 | 35 |
| Elektro | 73 | `CPL-5` | Metode & Piranti Teknik Modern | 13 | 34 |
| Elektro | 74 | `CPL-6` | Komunikasi Teknis Efektif | 10 | 14 |
| Elektro | 75 | `CPL-7` | Desain Sistem Elektro Cerdas & Ramah Lingkungan | 8 | 18 |
| Elektro | 76 | `CPL-8` | Manajemen Proyek & Technopreneurship | 10 | 13 |
| Industri | 50 | `CPL-1` | Pengetahuan Matematika, Sains & Keteknikindustrian | 18 | 53 |
| Industri | 51 | `CPL-2` | Perancangan Sistem Terintegrasi Multi-Aspek | 13 | 32 |
| Industri | 52 | `CPL-3` | Eksperimen & Analisis Data Keteknikindustrian | 4 | 12 |
| Industri | 53 | `CPL-4` | Penyelesaian Masalah Kompleks Teknik Industri | 10 | 25 |
| Industri | 54 | `CPL-5` | Metode & Peralatan Teknik Modern | 10 | 27 |
| Industri | 55 | `CPL-6` | Komunikasi Efektif Lisan & Tulisan | 4 | 9 |
| Industri | 56 | `CPL-7` | Manajemen Tugas & Evaluasi Batasan | 1 | 3 |
| Industri | 57 | `CPL-8` | Kerjasama Tim Multidisiplin & Multibudaya | 4 | 11 |
| Industri | 58 | `CPL-9` | Tanggung Jawab Sosial & Etika Profesi | 6 | 16 |
| Industri | 59 | `CPL-10` | Pembelajaran Sepanjang Hayat & Isu Terkini | 2 | 5 |
| Industri | 60 | `CPL-11` | Sistem Pengembangan Produk Industri Kreatif | 2 | 5 |
| Manufaktur | 61 | `CPL-1` | Sikap, Etika Profesi & Tanggung Jawab Warga Negara | 9 | 18 |
| Manufaktur | 62 | `CPL-2` | Pengetahuan Sains Dasar & Teknik Manufaktur | 19 | 19 |
| Manufaktur | 63 | `CPL-3` | Keterampilan Perancangan Produk & Proses | 28 | 30 |
| Manufaktur | 64 | `CPL-4` | Pemesinan, Fabrikasi & Teknologi Manufaktur | 37 | 43 |
| Manufaktur | 65 | `CPL-5` | Otomasi Industri & Sistem Manufaktur | 14 | 18 |
| Manufaktur | 66 | `CPL-6` | Manajemen Produksi & Kualitas | 14 | 19 |
| Manufaktur | 67 | `CPL-7` | Komunikasi Teknis & Kerjasama Tim | 22 | 29 |
| Manufaktur | 68 | `CPL-8` | Penelitian, Inovasi & Pembelajaran Sepanjang Hayat | 7 | 10 |
| Sipil | 41 | `CPL-1` | Sikap, Etika Profesional, dan Tanggung Jawab Sosial | 6 | 12 |
| Sipil | 42 | `CPL-2` | Matematika, Sains, dan Prinsip Rekayasa | 27 | 49 |
| Sipil | 43 | `CPL-3` | Desain Infrastruktur Berkelanjutan | 32 | 49 |
| Sipil | 44 | `CPL-4` | Eksperimen, Analisis Data, dan Teknologi Mutakhir | 23 | 39 |
| Sipil | 45 | `CPL-5` | Kolaborasi Multidisiplin dan Multikultural | 13 | 16 |
| Sipil | 46 | `CPL-6` | Manajemen Proyek Berkelanjutan | 11 | 15 |
| Sipil | 47 | `CPL-7` | Komunikasi Teknis | 9 | 13 |
| Sipil | 48 | `CPL-8` | Inovasi, Kreativitas, dan Kewirausahaan | 6 | 8 |
| Sipil | 49 | `CPL-9` | Pembelajaran Sepanjang Hayat & Respons Global | 3 | 3 |

Sumber resmi yang digunakan untuk verifikasi:

- [Teknik Industri](./kurikulum/kurikulum-obe-teknik-industri-lengkap-obe.md)
- [Teknik Elektro](./kurikulum/kurikulum-obe-teknik-elektro-lengkap-obe.md)
- [Teknik Manufaktur](./kurikulum/kurikulum-obe-teknik-manufaktur-lengkap-obe.md)
- [Teknik Sipil](./kurikulum/kurikulum-obe-teknik-sipil-lengkap-obe.md)

Agregat per prodi: pemetaan MK `74/91/150/130`, pemetaan CPL–CPMK
`198/201/186/204`, relasi CPL–RPS `74/91/150/130`, summary CPL
`660/480/480/540`, dan weight monitor `0` (urutan: Industri, Elektro,
Manufaktur, Sipil). Total bobot pada mapping CPL–CPMK yang tercatat adalah
`44,500`; nilai ini dicatat sebagai baseline untuk dibandingkan setelah cleanup.

## Data operasional dan integritas baseline

| Prodi | Mahasiswa fixture | KRS | KHS | Nilai komponen | Grade CPL resmi | Detail KHS CPL resmi | KRS/KHS lintas prodi |
|---|---:|---:|---:|---:|---:|---:|---:|
| Teknik Industri | 60 | 480 | 480 | 14,976 | 660 | 5,280 | 0 |
| Teknik Elektro | 60 | 480 | 480 | 14,316 | 480 | 3,840 | 0 |
| Teknik Manufaktur | 60 | 480 | 480 | 13,056 | 480 | 3,840 | 0 |
| Teknik Sipil | 60 | 480 | 480 | 13,440 | 540 | 4,320 | 0 |
| **Total** | **240** | **1,920** | **1,920** | **55,788** | **2,160** | **17,280** | **0** |

Tidak ditemukan mapping MK–CPL, mapping CPL–CPMK, atau grade CPL lintas prodi.
Semua 240 mahasiswa pada relasi kurikulum `SIM-*` memiliki NIM berawalan
`SIM`, marker sumber fixture, dan tidak memiliki kurikulum resmi terpasang.

## Akar masalah dan perubahan sumber

Sebelum perubahan ini, `_ensure_program()` membuat `SIM-{kode}-2022` dan
memanggil `_ensure_cpls()`, yang membuat CPL placeholder `IN/EL/MF/SI-CPL-*`.
`load_2022_cohort()` memanggil `_ensure_program()` untuk semua prodi. XML
`fixture_12_academic_fixture.xml` sendiri hanya mengatur parameter seed; hook
`post_init_hook` menjalankan seeder saat instalasi, bukan saat upgrade biasa.
Karena itu record lama tidak akan dihapus otomatis oleh upgrade.

Perubahan sumber di workspace:

1. Seeder kohort sekarang membuat identitas mahasiswa tanpa membuat kurikulum
   simulasi atau CPL placeholder.
2. Cakupan admin fixture kini dapat ditentukan dari XML ID mahasiswa fixture;
   penanda kurikulum lama tetap dibaca sebagai fallback kompatibilitas.
3. Test menegaskan seeding paksa tidak menambah XML ID kurikulum/CPL fixture
   dan memeriksa CPL resmi berdasarkan provenance, bukan kode saja.
4. Dokumentasi menjelaskan bahwa riwayat/hasil demo bersifat simulasi, tetapi
   master kurikulum dan CPL diimpor dari dokumen resmi.

File terkait: [fixture_seeder.py](../models/fixture_seeder.py),
[master_user.py](../models/master_user.py),
[test_academic_fixture.py](../tests/test_academic_fixture.py),
[academic_fixture.md](./academic_fixture.md),
[__manifest__.py](../__manifest__.py),
[fixture_12_academic_fixture.xml](../data/fixture_12_academic_fixture.xml), dan
[official_curriculum.py](../models/official_curriculum.py).

## Rencana cleanup yang menunggu persetujuan

Jika disetujui, proses akan membatasi diri pada database `erpobe_install`,
membuat backup terlebih dahulu, memvalidasi ulang kandidat dan relasi, lalu
menggunakan ORM Odoo:

1. Reassign `kurikulum_id` ke `KUR-2025` prodi yang sama untuk 240 mahasiswa
   fixture; tidak menghapus atau mengubah identitas mahasiswa, KRS, KHS, nilai,
   dosen, MK, CPMK, CPL resmi, maupun RPS.
2. Hapus 4 kurikulum fixture setelah semua FK mahasiswa bersih.
3. Hapus 40 CPL fixture; hasil audit saat ini menemukan nol relasi operasional
   pada setiap kandidat.
4. Hapus 44 XML ID fixture dan 44 marker provenance polimorfik terkait melalui
   ORM. Kedua tabel metadata ini tidak memiliki FK database otomatis ke record.
5. Verifikasi lagi 4 prodi, seluruh mapping/bobot resmi, relasi yatim, KRS/KHS,
   nilai, CPMK, dan CPL.

FK yang perlu diperhatikan: `mahasiswa.kurikulum_id` dan
`matakuliah.kurikulum_id` memakai `RESTRICT`; mapping MK–CPL, CPL–CPMK, dan
CPL–RPS memakai `CASCADE`; `grade_cpl.cpl_id` memakai `RESTRICT`;
`report_khs_cpl.cpl_id` dan `weight_monitor.cpl_id` memakai `SET NULL`.
`summary_cpl` juga dihitung langsung: nol untuk CPL fixture, sementara seluruh
summary yang terhitung terkait CPL resmi. Tidak ada FK yang terdeteksi untuk
`summary_cpl.cpl_id`, sehingga pemeriksaan relasi yatim tetap wajib.

## Validasi yang belum dilakukan

- **PASS:** SELECT-only audit pada target DB; klasifikasi empat prodi; syntax
  parse untuk tiga file Python yang berubah.
- **BELUM DILAKUKAN:** backup, perubahan database, penghapusan record, validasi
  pasca-cleanup, test Odoo, install database baru, atau upgrade modul.
- Jumlah record yang dihapus dan relasi yang dibersihkan saat ini **0**.
- Karena audit harus ditinjau sebelum penghapusan, hasil akhir cleanup dan
  pengujian upgrade belum dapat dinyatakan PASS.
