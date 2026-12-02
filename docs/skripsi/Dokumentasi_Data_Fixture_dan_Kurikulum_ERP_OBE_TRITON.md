# Dokumentasi Data Fixture dan Kurikulum ERP OBE TRITON

> **Status revisi:** dikonsolidasikan dengan berkas Word *Catatan keterbatasan penelitian prodi*.
> Bila narasi Word dan teks audit berbeda, narasi Word dijadikan acuan utama dan
> perbedaannya dicatat pada Bagian 14.

## 1. Pendahuluan

Dokumen ini mencatat hasil audit baca-saja atas data kurikulum yang tersimpan di
repository dan jalur pembentukan data akademik modul `erpobe`, serta catatan
keterbatasan penelitian per program studi. Tujuannya adalah membedakan data
rujukan kurikulum, data demonstrasi/simulasi, hasil turunan, serta data bawaan
sistem. Istilah "resmi" di sini menunjukkan sumber yang dirujuk oleh berkas
kurikulum repository; audit ini tidak mengesahkan keaslian, persetujuan senat,
atau keberlakuan administratif dokumen di luar repository.

Fixture mahasiswa, riwayat akademik, nilai, dan RPS dibuat untuk demonstrasi
atau pengujian. Data itu bukan rekam akademik universitas yang sebenarnya dan
tidak boleh dipakai untuk keputusan akademik, pelaporan resmi, atau akreditasi.

## 2. Ruang Lingkup Dokumentasi

Audit meliputi:

- Empat dokumen kurikulum di `docs/kurikulum/`.
- Manifest, hook instalasi, XML data, CSV keamanan, model, seeder, importer,
  generator XML, serta dokumentasi fixture modul.
- Relasi model yang membentuk KRS, RPS, nilai OBE, dan KHS.
- Penghitungan jumlah baris sumber menggunakan parser tabel yang sama
  prinsipnya dengan importer kurikulum.
- Catatan keterbatasan penelitian per program studi (berkas Word), yang
  menjadi acuan utama untuk narasi keterbatasan data.

Audit **tidak** menginstal atau meng-upgrade Odoo, menjalankan seeder,
mengakses atau mengubah database, maupun memeriksa jumlah record aktual pada
database. Karena itu jumlah runtime/database di bawah dinyatakan sebagai
definisi kode atau jumlah baris dokumen, bukan hasil query database.

## 3. Sumber Data

| Sumber | Isi dan peran yang terverifikasi | Klasifikasi |
|---|---|---|
| Catatan keterbatasan penelitian prodi (Word) | Narasi keterbatasan per prodi: jumlah MK dan CPMK, jumlah dosen, bagian OBE yang direkonstruksi/diusulkan, serta bagian yang disimulasikan | Acuan narasi utama |
| [Kurikulum Teknik Sipil](../kurikulum/kurikulum-obe-teknik-sipil-lengkap-obe.md) | Identitas program, CPL, mata kuliah, CPMK, pemetaan dan bobot, komponen penilaian, matriks CPL–MK, validasi dan referensi | Rujukan repository; CPMK/pemetaan menyatakan `USULAN-OBE` |
| [Kurikulum Teknik Industri](../kurikulum/kurikulum-obe-teknik-industri-lengkap-obe.md) | Sama; termasuk mata kuliah pilihan ber-kode placeholder `IDT602XX` | Rujukan repository; CPMK/pemetaan menyatakan `USULAN-OBE` |
| [Kurikulum Teknik Manufaktur](../kurikulum/kurikulum-obe-teknik-manufaktur-lengkap-obe.md) | Sama; termasuk mata kuliah pilihan ber-kode placeholder `MNF602XX` | Rujukan repository; CPMK/pemetaan menyatakan `USULAN-OBE` |
| [Kurikulum Teknik Elektro](../kurikulum/kurikulum-obe-teknik-elektro-lengkap-obe.md) | Sama; identitas menyebut kurikulum 2025 revisi 2026 pasca AL dan pilihan ber-kode `ELT602XX` | Rujukan repository; CPMK/pemetaan menyatakan `USULAN-OBE` |
| [Bootstrap program studi](../../data/fixture_01_fakultas_prodi.xml) | Satu fakultas dan empat master prodi dengan kode pendek internal `IN`, `SI`, `MF`, `EL` | Fixture XML |
| [Bootstrap tahun ajaran dan rombel](../../data/fixture_02_tahun_ajaran_rombels.xml) | Sepuluh periode akademik dan rombel cohort 2022 serta 2026 | Fixture XML |
| [Bootstrap komponen penilaian](../../data/fixture_05_komponen_bobot.xml) | Sebelas master komponen penilaian | Fixture XML; sebagian referensi dipakai seeder |
| [Flag fixture](../../data/fixture_12_academic_fixture.xml) | Parameter `erpobe.fixture.seed_enabled=True` untuk instalasi baru | Konfigurasi fixture |
| [Importer kurikulum](../../models/official_curriculum.py) | Membaca empat dokumen Markdown, memetakan tabel ke model Odoo, menyinkronkan histori, RPS dan nilai | Implementasi utama |
| [Seeder cohort](../../models/fixture_seeder.py) | Profil dosen/mahasiswa dan bootstrap cohort 2022 | Implementasi fixture |
| [Generator bootstrap XML](../../tools/generate_demo_data.py) | Membentuk empat file XML bootstrap, bukan record histori akademik | Alat penghasil fixture |
| [Manifest](../../__manifest__.py), [hook modul](../../__init__.py) | Memuat berkas data dan memanggil fixture setelah instalasi | Konfigurasi instalasi |
| [Model provenance](../../models/academic_fixture.py) | Kurikulum dan penanda sumber fixture per record | Metadata provenance |
| [Dokumentasi fixture terdahulu](../academic_fixture.md), [ringkasan data prodi](../data_prodi.md) | Bahan pembanding untuk menemukan informasi lama yang tidak sama dengan jalur aktif | Bukan sumber utama hitungan aktif |

File CSV dalam manifest modul hanya
[ir.model.access.csv](../../security/ir.model.access.csv), yaitu deklarasi
akses model, bukan dataset akademik. File `audit_cron.xml` mendefinisikan
pekerjaan pembersihan audit log, bukan data kurikulum atau histori mahasiswa.
Tidak ditemukan file CSV fixture akademik yang dimuat oleh manifest.

## 4. Klasifikasi Data

| Kategori | Makna dalam audit ini | Contoh |
|---|---|---|
| **Official / Actual** | Data kurikulum yang tercantum di empat dokumen rujukan; "actual" pada field `origin` hanya berarti nilai/KRS aktual yang dimasukkan pengguna, bukan otomatis berarti data kurikulum resmi | Struktur kurikulum, CPL, mata kuliah, kode/semester/SKS/status MK yang diimpor; nilai aktual yang dicatat dosen |
| **Fixture / Simulated** | Identitas demonstrasi, pengaturan, isi contoh, atau nilai simulasi yang dibuat untuk pengujian | Mahasiswa cohort 2022, NIM/email simulasi, dosen simulasi Sipil, NIP/email/kontak dosen, RPS dummy, nilai `origin=simulated` |
| **Reconstructed / Proposed (Usulan)** | Bagian OBE yang tidak tercantum lengkap di sumber dan dikembangkan sebagai rekonstruksi/usulan berdasarkan struktur kurikulum; berstatus `USULAN-OBE` pada dokumen | Rincian CPMK, pemetaan dan bobot CPL–CPMK, bobot CPMK–MK, komponen penilaian |
| **Derived / Generated** | Record atau angka yang dihitung/dibentuk dari relasi atau hasil sumber lain | Nilai CPMK/MK/CPL, baris KHS, histori KRS buatan importer, mapping MK–CPL yang dibentuk dari mapping CPL–CPMK |
| **System Default** | Default model/Odoo yang bukan pernyataan kurikulum maupun fixture akademik tertentu | Nilai default target 70 dan data bawaan Odoo; ACL/kelompok yang didefinisikan modul adalah konfigurasi keamanan, bukan dataset akademik. Master nilai/metode yang secara eksplisit dibuat seeder tetap fixture, bukan default sistem |

Klasifikasi bisa berlapis. RPS yang memakai MK dan CPMK dari dokumen tetapi berisi
tujuan, materi, referensi atau aktivitas simulasi adalah **hasil generated
dengan konten simulasi**, bukan RPS resmi. Status `final` pada RPS hanya status
workflow/bobot; bukan bukti persetujuan program studi.

Model `erpobe.akademik.fixture.source` menyimpan `source_type`:
`official`, `mixed`, `dummy`, dan `derived`, beserta `fixture_key`,
`record_model`, `record_id`, catatan, dan URL sumber. Model kurikulum juga
memiliki `source_type` bernilai `official`, `mixed`, atau `dummy`. Ini metadata
provenance terpisah dari field `origin`; model-model akademik tidak seluruhnya
memiliki salah satu penanda tersebut.

## 5. Data Kurikulum Resmi per Program Studi

### 5.1 Identitas dan hitungan tabel

Identitas di bawah disalin dari bagian identitas dokumen. Jumlah adalah baris
data yang dibaca dari tabel dokumen, bukan jumlah record yang ditemukan pada
database. Kolom semester menunjukkan banyaknya entri mata kuliah per semester
di tabel sumber.

| Program studi | Kode prodi di dokumen | Jenjang | Tahun kurikulum di dokumen | Total SKS lulus (identitas) | CPL | MK | CPMK | Pemetaan CPL–CPMK | Bobot CPL–CPMK | Bobot CPMK–MK | Baris komponen penilaian | MK per semester (1–8) |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Teknik Sipil | 55201 | Sarjana (S1) | 2025 | 151 | 9 | 56 | 168 | 204 | 204 | 168 | 224 | 8, 8, 8, 9, 8, 9, 5, 1 |
| Teknik Industri | 55202 | Sarjana (S1) | 2025 | 144 | 11 | 64 | 192 | 198 | 198 | 192 | 256 | 9, 8, 10, 8, 11, 10, 6, 2 |
| Teknik Elektro | 53814 | Sarjana (S1) | 2025 (Revisi 2026 Pasca AL) | 147 | 8 | 62 | 186 | 201 | 201 | 186 | 248 | 8, 9, 9, 10, 10, 8, 6, 2 |
| Teknik Manufaktur | 53201 | Sarjana (S1) | 2025 | 150 | 8 | 55 | 165 | 186 | 186 | 165 | 220 | 8, 8, 9, 9, 9, 8, 3, 1 |
| **Jumlah baris sumber** | — | — | — | — | **36** | **237** | **711** | **789** | **789** | **711** | **948** | — |

Jumlah MK dan CPMK pada tabel ini sama dengan angka pada catatan keterbatasan
(Word): Sipil 56/168, Industri 64/192, Elektro 62/186, Manufaktur 55/165.
Setiap MK memiliki 3 CPMK dan 4 baris komponen penilaian pada dokumen sumber.

Masing-masing CPL pada dokumen memuat kode, nama/judul, kategori, dan deskripsi
lengkap. Importer menyimpan kode ke `kode_cpl`, judul ke `nama_cpl`, deskripsi
ke `name`, dan **teks kategori dokumen** ke `indikator_capaian`. Field
`jenis_cpl` justru diisi dari klasifikasi internal di
[cpl_classification.py](../../models/cpl_classification.py); keduanya tidak
boleh dianggap sebagai kolom yang sama.

Tabel mata kuliah sumber memuat kode, nama, semester, SKS teori, SKS praktik,
total SKS, dan status. Importer memetakan semuanya ke `master.matakuliah`
termasuk `status_mk`; identitas baris kursus menggunakan gabungan kode,
semester, dan nama agar kode placeholder pilihan tidak menyatukan beberapa MK.
Tabel CPMK memuat kode/nama mata kuliah, kode CPMK, nama CPMK, dan deskripsi.
Importer memetakan deskripsi CPMK ke `akademik.cpmk.name` dan nama CPMK ke
`indikator`.

Dokumen teknis ini tidak menyalin ulang 237 baris mata kuliah, 711 rumusan
CPMK, dan seluruh 36 deskripsi CPL. Daftar dan uraian lengkap tetap berada di
empat dokumen sumber yang ditautkan pada Bagian 3; tabel di sini mencatat
cakupan field, hitungan, dan pemetaan implementasinya agar sumber tunggal tidak
bercabang.

| Program studi | Status mata kuliah pada dokumen dan jumlah baris |
|---|---|
| Teknik Sipil | Wajib Kurikulum 4; Wajib Universitas 3; Wajib Prodi 44; Wajib Fakultas 3; Wajib Luar Kampus 2 |
| Teknik Industri | Wajib Kurikulum 4; Wajib Inti Prodi 44; Wajib Universitas 3; Wajib Fakultas 3; Wajib Prodi 2; Wajib Capstone 2; Pilihan Peminatan 4; Wajib Luar Kampus 2 |
| Teknik Elektro | Wajib Kurikulum 4; Wajib Prodi (BSM) 12; Wajib Inti Prodi 31; Wajib Universitas 3; Wajib Prodi 2; Wajib Fakultas 3; Pilihan Peminatan 5; Wajib Luar Kampus 2 |
| Teknik Manufaktur | Wajib Kurikulum 4; Wajib Inti Prodi 37; Wajib Universitas 3; Wajib Fakultas 3; Wajib Capstone 2; Pilihan Peminatan 2; Wajib Prodi 2; Wajib Luar Kampus 2 |

Jumlah SKS seluruh baris MK (termasuk opsi pilihan) adalah 148 untuk Sipil,
150 untuk Industri, 149 untuk Elektro, dan 148 untuk Manufaktur. Angka ini
berbeda dari "Total SKS Lulus" pada identitas dokumen (berturut-turut 151, 144,
147, 150). Karena baris pilihan dapat merupakan alternatif dan dokumen tidak
menjelaskan rekonsiliasi aritmetika ini, audit mencatatnya sebagai perbedaan
yang perlu diklarifikasi, bukan menyimpulkan angka mana yang benar.

### 5.2 Pemetaan dan tingkat pengesahan

Dokumen memuat pemetaan CPL–CPMK, bobot CPL–CPMK, bobot CPMK–MK, komponen
penilaian, matriks CPL–MK, dan bagian validasi/referensi. Importer membaca
bagian 2–8: CPL, MK, CPMK, pemetaan CPL–CPMK dan bobotnya, bobot CPMK–MK,
serta komponen penilaian. Dari pemetaan CPL–CPMK itu importer juga membentuk
baris langsung MK–CPL.

**Bagian 9 matriks CPL–MK tidak dibaca langsung oleh importer.** Karena itu
baris matriks yang ditampilkan dalam dokumen sumber bukan jalur input terpisah
yang diverifikasi sinkronnya dengan relasi database. Bagian 1 identitas prodi
juga tidak diparse/importer ke master prodi; prodi ditemukan lewat external ID
XML.

Keempat dokumen memberi status `USULAN-OBE` pada rumusan CPMK dan pemetaannya,
dengan keterangan bahwa CPMK perlu disahkan pengampu melalui RPS. Importer
tetap merekam baris tersebut dengan `source_type=official` karena asal
berkasnya dokumen kurikulum, tetapi label provenance itu **tidak** membuktikan
bahwa usulan telah disahkan. Tidak ditemukan daftar Sub-CPMK atau model
Sub-CPMK dalam dokumen/model yang diaudit.

Catatan keterbatasan (Word) memperluas pernyataan ini: selain rincian CPMK dan
pemetaan CPL–CPMK, **pembobotan (CPL–CPMK dan CPMK–MK) serta komponen
penilaian** juga diperlakukan sebagai hasil rekonstruksi/usulan, bukan data
kurikulum yang tercantum eksplisit. Dokumen ini mengikuti pernyataan Word
tersebut.

### 5.3 Catatan keterbatasan per program studi

Bagian ini merangkum catatan keterbatasan penelitian (Word) dan melengkapinya
dengan temuan audit.

**Teknik Sipil — 56 MK, 168 CPMK**

- Data mata kuliah dan struktur kurikulum mengacu pada dokumen kurikulum yang tersedia.
- CPMK, pemetaan CPL–CPMK, pembobotan, dan komponen penilaian yang belum tercantum secara lengkap dikembangkan melalui **rekonstruksi**.
- Data dosen resmi belum tersedia: enam nama dosen, NIP, email, dan data kontak adalah simulasi. Karena itu tim pengajar, RPS, dan beberapa data operasional akademik menggunakan data simulasi.

**Teknik Industri — 64 MK, 192 CPMK**

- Data kurikulum dan 13 data dosen mengacu pada sumber yang tersedia (nama/bidang; NIP, email, dan kontak tetap dibentuk dengan pola simulasi).
- Rincian nama CPMK, pemetaan dan bobot CPL–CPMK, bobot CPMK terhadap MK, serta komponen penilaian dikembangkan sebagai **usulan** berdasarkan struktur kurikulum.
- Data RPS dan informasi akademik operasional yang tidak tersedia dilengkapi dengan data simulasi.

**Teknik Elektro — 62 MK, 186 CPMK**

- Data kurikulum dan 14 data dosen menggunakan sumber yang tersedia (nama/bidang; NIP, email, dan kontak tetap simulasi). Identitas dokumen menyebut kurikulum 2025 revisi 2026 pasca AL.
- Rincian CPMK, pemetaan CPL–CPMK, pembobotan, dan komponen penilaian yang belum tersedia secara eksplisit dikembangkan melalui **rekonstruksi**.
- Data RPS, tim pengajar yang tidak tercantum dalam master dosen, serta informasi akademik operasional lainnya menggunakan data simulasi.

**Teknik Manufaktur — 55 MK, 165 CPMK**

- Data kurikulum dan 14 data dosen mengacu pada sumber yang tersedia (nama/bidang; NIP, email, dan kontak tetap simulasi).
- Rincian CPMK, hubungan CPL–CPMK, pembobotan capaian pembelajaran, dan komponen penilaian yang belum tersedia secara lengkap dikembangkan sebagai **usulan implementasi OBE**.
- Data RPS dan informasi akademik operasional yang tidak ditemukan dalam sumber resmi dilengkapi dengan data simulasi.

## 6. Data Fixture dan Data Simulasi

### 6.1 Fixture bootstrap

Semua file XML berikut memiliki `<odoo noupdate="1">`; dibuat oleh
`tools/generate_demo_data.py` dan didaftarkan pada manifest.

| Data | Definisi di source | Keterangan |
|---|---:|---|
| Fakultas Teknik | 1 | `erpobe.master.fakultas`, external ID `fakultas_teknik` |
| Program studi | 4 | `erpobe.master.prodi`: Teknik Industri/`IN`, Sipil/`SI`, Manufaktur/`MF`, Elektro/`EL` |
| Tahun ajaran | 10 | Lima tahun 2022/2023–2026/2027, masing-masing ganjil dan genap; 2025/2026 genap didefinisikan aktif |
| Rombel | 32 | 4 prodi × 2 cohort (2022, 2026) × 4 kelas (A–D); cohort seeder hanya memakai A dan B tahun 2022 |
| Komponen penilaian | 11 | Tugas, Kehadiran, Proyek, UAS, Kuis, UTS, Presentasi, Praktikum, Studi Kasus, TBP, Aktivitas Penilaian Khusus |
| Flag konfigurasi | 1 | `erpobe.fixture.seed_enabled=True`; bukan record akademik |

### 6.2 Record yang dibuat seeder aktif

`post_init_hook` memanggil `load_2022_cohort_if_enabled()`. Jalur aktif
`_load_2022_cohort()` memanggil `_ensure_components`, `_ensure_methods`,
`_ensure_grades`, `_ensure_teachers`, dan `_ensure_program` untuk empat prodi.
`_ensure_program` membentuk identitas mahasiswa; **tidak** membuat master MK,
penawaran, KRS, RPS atau nilai di tahap cohort ini.

| Record | Definisi/target di kode | Asal dan batasan |
|---|---:|---|
| Mahasiswa cohort 2022 | 60 per prodi; total 240 | Seluruh nama, NIM `SIM...`, email `@example.test`, status, semester berjalan, dan penempatan rombel adalah simulasi |
| Pembagian mahasiswa | 30 kelas A + 30 kelas B per prodi | Indeks 1–15 dan 31–45 masuk A; indeks lainnya masuk B. XML juga mendefinisikan kelas C/D, tetapi seeder cohort ini tidak menempatkan mahasiswa ke sana |
| Profil dosen | 13 Industri + 14 Elektro + 14 Manufaktur + 6 Sipil = 47 assignment; 46 profil unik setelah satu kunci Muhamad Ali dipakai lintas Industri/Elektro | Nama/bidang Industri, Elektro, Manufaktur berasal dari daftar hard-coded seeder dengan catatan ringkasan sumber `data_prodi.md` (sesuai Word: "mengacu pada sumber yang tersedia"); Sipil 6 nama dan seluruh data kontak adalah simulasi (sesuai Word: data dosen resmi Sipil belum tersedia). NIP dan email semuanya dibentuk dengan pola simulasi |
| Admin prodi dan akun portal | Jumlah tidak tetap | `load_erpobe_fixture_users()` mempertimbangkan prodi/profil dan akun yang sudah ada; jumlah database tidak disimpulkan dari kode |
| Master metode pembelajaran | 4 kunci fixture | Case Method, Project Based Learning, Kuliah Interaktif, Praktik dan Laboratorium |
| Master grade | 4 kunci fixture | A–D dan batas nilai/bobot yang ditetapkan `_ensure_grades()`; bukan ketentuan resmi dokumen kurikulum |
| Referensi RPS simulasi | 4 per prodi saat katalog dibuat (hingga 16 kunci prodi) | Placeholder modul, panduan praktik, studi kasus, panduan asesmen; bukan sumber bibliografi resmi |

Profil mahasiswa menyimpan hubungan ke rombel, dosen wali, dan kemudian
kurikulum. Seeder memasangkan cohort 2022 ke `KUR-2025` prodi yang sama.
Hubungan itu hanya kebutuhan demonstrasi; **tidak** membuktikan kurikulum 2025
berlaku historis untuk cohort 2022.

### 6.3 Kategori yang bukan dibuat oleh seeder cohort

| Jenis data | Pembentukan aktif yang ditemukan |
|---|---|
| Program studi | Master awal ada pada XML; importer memakai external ID. Catatan sumber prodi tidak membuktikan seluruh kodenya merupakan kode resmi pada dokumen kurikulum |
| Kurikulum, CPL, MK, CPMK, mapping | Dibentuk/disinkronkan oleh importer dari dokumen kurikulum; bukan oleh cohort seeder. CPMK, mapping, bobot, dan komponen berstatus usulan/rekonstruksi |
| Penawaran dan KRS | Dibentuk kemudian oleh `sync_academic_history()` berdasarkan periode dan master MK yang sudah diimpor |
| KHS | Disinkronkan dari KRS/nilai melalui `erpobe.report.khs.action_generate_khs()` |
| RPS | Record RPS dibuat untuk penawaran; RPS merupakan simulasi ketika berisi konten yang dibentuk importer |
| Nilai komponen | Dibuat sebagai nilai simulasi hanya untuk KRS disetujui yang memiliki RPS final |
| Nilai CPMK/MK/CPL | Record dan hasil turunan dari RPS, KRS, bobot dan nilai komponen; bukan nilai resmi |
| Sub-CPMK | Tidak ditemukan model, parser, atau tahap generator aktif |

## 7. Data Turunan (Derived Data)

1. Importer membuat kurikulum `KUR-2025`, CPL, master MK dan CPMK dengan
   kunci natural pada prodi/kode/identitas. Mapping CPL–CPMK dibentuk dari
   bagian 5 dokumen; bobot CPL–CPMK berasal dari bagian 6.
2. Baris `erpobe.akademik.mk.cpl` dibuat dari pasangan MK/CPL yang muncul pada
   mapping CPL–CPMK, bukan diparse langsung dari matriks bagian 9.
3. Hubungan penawaran mengikat periode akademik, prodi, rombel dan baris MK.
   `sync_academic_history()` menyeleksi MK yang mempunyai `identity_key` dan
   membuat penawaran/line untuk histori semester mahasiswa yang tersedia.
4. RPS pada line penawaran menggunakan master CPMK/MK/CPL tersebut. Komponen
   dan bobot mengikuti tabel komponen/bobot dokumen bila cocok; teks tujuan,
   materi, referensi placeholder, dan detail simulasi tidak menjadi dokumen
   RPS resmi.
5. Untuk semester 6, `_sync_semester6_operations()` mengisi konten RPS
   simulasi: aktivitas mingguan, metode, rubrik, kriteria, tim pengampu dan
   komponen; validasi bobot dilakukan sebelum RPS difinalisasi.
6. Nilai komponen dibuat untuk baris KRS yang disetujui dan RPS final.
   `_generate_dummy_grades()` menghasilkan angka deterministik dari seed
   konfigurasi, NIM, kode MK, jenis komponen dan indeks komponen. Nilai ini
   tetap simulasi, bukan observasi mahasiswa.
7. `erpobe.grade.cpmk` menghitung nilai dari nilai komponen/bobot RPS;
   `erpobe.grade.mk` menghitung nilai MK dari CPMK/bobot; `erpobe.grade.cpl`
   mengagregasi capaian CPL lintas MK. Ketiganya adalah data hasil perhitungan,
   bukan input kurikulum.
8. `erpobe.report.khs` membentuk ringkasan per mahasiswa dan periode dari
   KRS disetujui beserta grade MK/CPMK/CPL/komponen. Jadi KHS fixture juga
   merupakan keluaran simulasi/hasil sinkronisasi.

Nilai target default CPL/CPMK adalah 70 pada model, kecuali nilai target
diberikan dari sumber lain. Dokumen kurikulum yang diimpor tidak menyediakan
field target tersebut sebagai bagian tabel CPL/CPMK yang diparse; default model
tidak boleh dilaporkan sebagai target resmi.

## 8. Rincian Jumlah Data

### 8.1 Jumlah yang dapat dihitung dari kode dan dokumen

| Jenis data | Sumber | Jumlah terdefinisi/terhitung | Semester/tahun | Status verifikasi |
|---|---|---:|---|---|
| Fakultas/prodi | `fixture_01_fakultas_prodi.xml` | 1 fakultas; 4 prodi | — | Definisi XML; database belum diverifikasi |
| Tahun ajaran | `fixture_02_tahun_ajaran_rombels.xml` | 10 periode | 2022/23–2026/27, ganjil/genap | Definisi XML; database belum diverifikasi |
| Rombel | `fixture_02_tahun_ajaran_rombels.xml` | 32 | 2022 dan 2026; A–D | Definisi XML; hanya 2022 A/B yang digunakan cohort seeder |
| Mahasiswa simulasi | `_ensure_students()` | 240 = 4 × 60; 30 A + 30 B per prodi | Angkatan 2022; `semester_saat_ini=8` pada data yang dibentuk | Target terprogram; **jumlah aktual database belum diverifikasi** |
| Dosen | `PROGRAMS`, `_ensure_teachers()` | 47 penugasan program (Sipil 6, Industri 13, Elektro 14, Manufaktur 14); 46 key/profile unik setelah deduplikasi | — | Hitungan deklarasi kode; record database belum diverifikasi |
| CPL sumber | Empat dokumen | 36 baris: 9 Sipil, 11 Industri, 8 Elektro, 8 Manufaktur | Kurikulum 2025 (Elektro mencatat revisi 2026) | Hitungan dokumen; record database belum diverifikasi |
| MK sumber | Empat dokumen | 237 baris: 56 Sipil, 64 Industri, 62 Elektro, 55 Manufaktur | Semester 1–8 | Hitungan dokumen; sesuai catatan Word; record database belum diverifikasi |
| CPMK sumber | Empat dokumen | 711 baris: 168 Sipil, 192 Industri, 186 Elektro, 165 Manufaktur | Per MK | Hitungan dokumen; sesuai catatan Word; status `USULAN-OBE`/rekonstruksi; record database belum diverifikasi |
| Mapping CPL–CPMK | Bagian 5 dokumen | 789 baris | — | Hitungan dokumen; importer membaca tabel ini; berstatus usulan |
| Bobot CPL–CPMK | Bagian 6 dokumen | 789 baris | — | Hitungan dokumen; importer membaca tabel ini; berstatus usulan menurut Word |
| Bobot CPMK–MK | Bagian 7 dokumen | 711 baris | — | Hitungan dokumen; importer membaca dan memakai bobot saat membentuk RPS; berstatus usulan menurut Word |
| Komponen penilaian kurikulum | Bagian 8 dokumen | 948 baris (baris spesifikasi, bukan 948 master komponen unik) | Per MK | Hitungan dokumen; record master dideduplikasi berdasarkan nama/tipe; berstatus usulan menurut Word |
| KRS/KRS line | Seeder histori | Tidak konstan: dibentuk per mahasiswa, semester tersedia, penawaran dan seleksi MK; batas KRS 24 SKS | Dapat meliputi semester 1–8 | Jumlah hasil aktual database belum diverifikasi |
| RPS/kegiatan/rubrik | Importer | RPS dicari/dibentuk per line penawaran; konten kegiatan/rubrik eksplisit dilengkapi pada alur semester 6 | Umumnya histori semester 1–8; konten lengkap eksplisit khusus operasi semester 6 | Jumlah record aktual database belum diverifikasi |
| Nilai komponen/CPMK/MK/CPL/KHS | Generator dan compute/sync model | Bergantung pada KRS disetujui, RPS final, komponen aktif dan periode | Periode akademik pada KRS | Jumlah aktual database belum diverifikasi |

`dry_run` pada `sync_academic_history()` hanya memberi ringkasan rencana untuk
data yang sudah ada; seeder post-install memakai mode `fill_missing`. Tidak ada
perhitungan dalam audit ini yang mengklaim hasil yang telah tersimpan di suatu
database.

## 9. Relasi Antar-Model

### 9.1 Alur kurikulum OBE dan nilai

```mermaid
flowchart LR
    DOC["Dokumen kurikulum Markdown"] --> IMP["erpobe.official.curriculum"]
    IMP --> CUR["erpobe.akademik.kurikulum"]
    IMP --> CPL["erpobe.akademik.cpl"]
    IMP --> MK["erpobe.master.matakuliah"]
    MK --> CPMK["erpobe.akademik.cpmk"]
    CPL --> MAP["erpobe.akademik.cpl.mk.cpmk"]
    CPMK --> MAP
    MK --> MKCPL["erpobe.akademik.mk.cpl"]
    CPL --> MKCPL
    MK --> OFFERLINE["erpobe.akademik.penawaran.line"]
    OFFERLINE --> RPS["erpobe.akademik.rps"]
    CPMK --> RPS
    RPS --> RPSCOMP["RPS komponen dan bobot"]
    RPS --> ACT["Kegiatan dan rubrik RPS"]
    KRS["Mahasiswa / KRS line disetujui"] --> GRADECOMP["erpobe.grade.komponen"]
    RPSCOMP --> GRADECOMP
    GRADECOMP --> GRADECPMK["erpobe.grade.cpmk"]
    CPMK --> GRADECPMK
    GRADECPMK --> GRADEMK["erpobe.grade.mk"]
    MK --> GRADEMK
    MAP --> GRADECPL["erpobe.grade.cpl"]
    GRADECPMK --> GRADECPL
    GRADEMK --> KHS["erpobe.report.khs dan detail"]
    GRADECPMK --> KHS
    GRADECPL --> KHS
    GRADECOMP --> KHS
```

### 9.2 Alur mahasiswa dan kegiatan akademik

```mermaid
flowchart TD
    PRODI["erpobe.master.prodi"] --> ROMBEL["erpobe.master.rombel"]
    CUR["erpobe.akademik.kurikulum KUR-2025"] --> MHS["erpobe.master.mahasiswa"]
    ROMBEL --> MHS
    DOSEN["erpobe.master.dosen"] --> MHS
    MHS --> KRS["erpobe.akademik.krs"]
    TAHUN["erpobe.akademik.tahunajaran"] --> OFFER["erpobe.akademik.penawaran"]
    PRODI --> OFFER
    ROMBEL --> OFFER
    OFFER --> OFFERLINE["erpobe.akademik.penawaran.line"]
    MK["erpobe.master.matakuliah"] --> OFFERLINE
    OFFER --> KRS
    KRS --> KRSLINE["erpobe.akademik.krs.line"]
    OFFERLINE --> KRSLINE
    OFFERLINE --> RPS["erpobe.akademik.rps"]
    RPS --> NILAI["Nilai komponen dan nilai turunan"]
    KRSLINE --> NILAI
    NILAI --> KHS["erpobe.report.khs"]
```

Diagram menggambarkan foreign key/relasi yang ditemukan pada model, bukan
persetujuan terhadap data simulasi. Tidak ada tahap Sub-CPMK pada alur aktif.
Detail KHS dihubungkan ke record grade sumber; komponen KHS juga memiliki
field `origin` related dari grade komponen.

## 10. Mekanisme Pembentukan Data

1. **Instalasi:** manifest mendaftarkan file XML sebagai `data`; konfigurasi
   flag fixture bernilai `True` pada bootstrap baru. `post_init_hook(env)` di
   [__init__.py](../../__init__.py#L7) memanggil
   `erpobe.fixture.seeder.load_2022_cohort_if_enabled()`. Hook ini berjalan
   setelah instalasi, bukan pada upgrade biasa.
2. **Pemeriksaan flag dan idempotensi:** seeder membaca
   `erpobe.fixture.seed_enabled`, lalu memeriksa
   `erpobe.fixture.academic_history_initialized`. Bila sudah `True`, seeder
   tidak mengulang bootstrap awal. Versi cohort disimpan terpisah pada
   `erpobe.fixture.2022_cohort_seed_version`.
3. **Master awal:** XML membentuk fakultas, prodi, periode, rombel, komponen
   penilaian dan flag. `noupdate="1"` mencegah loader XML mengubah record
   lama pada pembaruan modul.
4. **Cohort dan pendukung:** `_load_2022_cohort()` memastikan komponen,
   metode pembelajaran, grade A–D, dosen dan mahasiswa. ID stabil
   `fixture_*` dicatat di `ir.model.data`. Mahasiswa dibentuk dengan 60 indeks
   per prodi dan dibagi ke kelas A/B.
5. **Kurikulum:** `official_curriculum._load_all()` membaca file melalui
   `_read_document()`, memanggil `import_one()` untuk setiap prodi, lalu
   `_activate_2025_genap()` dan `_sync_semester6_operations()`. Importer
   mencari/membuat `KUR-2025`, CPL, MK, CPMK, relasi CPL–CPMK/MK–CPL, bobot
   dan master komponen dari bagian dokumen yang diparse.
6. **Kurikulum cohort:** `_assign_fixture_students_to_official_curricula()`
   mencari tepat 60 external ID mahasiswa per program dan menghubungkan
   mereka ke kurikulum prodi `KUR-2025`. Ini relasi fixture, bukan pernyataan
   kohort historis mengikuti kurikulum tersebut.
7. **Penawaran, KRS, RPS:** post-init memanggil
   `sync_academic_history(mode="fill_missing", seed=...)`. Untuk setiap prodi,
   mahasiswa angkatan 2022, semester, dan MK resmi yang memiliki identitas,
   metode ini memastikan periode, penawaran, line MK, RPS, KRS dan line KRS.
   MK wajib dan opsi dipilih dalam batas maksimal 24 SKS; penawaran/riwayat
   yang tidak tersedia atau melampaui batas dapat menghasilkan warning dan
   dilewati.
8. **Nilai dan KHS:** untuk KRS disetujui yang mengacu ke RPS final,
   `_generate_dummy_grades()` menghasilkan nilai per komponen aktif. Metode
   ini memastikan record grade CPMK/MK/CPL turunan dan menandai mahasiswa
   untuk sinkronisasi KHS melalui `_sync_khs_batch()` /
   `action_generate_khs()`.
9. **RPS semester 6:** `_sync_semester6_operations()` mengisi kegiatan,
   rubrik, kriteria, referensi simulasi, dosen pengampu dan bobot RPS untuk
   MK semester 6, kemudian memvalidasi bobot sebelum finalisasi. Helper
   `_ensure_academic_history_rps()` yang dipakai histori semester lain
   memastikan RPS, komponen dan bobot; helper itu sendiri tidak membentuk
   katalog mingguan/rubrik lengkap seperti operasi semester 6.
10. **Pengulangan aman:** `_upsert_many()` menggunakan external ID stabil,
    memperbarui record fixture yang sama, mempertahankan RPS berstatus final,
    dan membuat external ID untuk record baru. Pembentukan histori mode
    `fill_missing` tidak menghapus data lama. Seeder cohort juga menjaga nilai
    profil fixture yang telah ada. Tidak ada proses pembersihan massal.
11. **Perlindungan actual:** generator nilai melewati grade yang sudah
    `origin=actual`; grade simulasi yang sudah ada tidak diacak ulang kecuali
    pemanggil meminta `force`. Importer kurikulum menulis ulang record master
    yang cocok agar sesuai berkas sumber (bukan menghapusnya), sehingga
    perubahan manual pada master yang sama dapat tersinkron kembali dari
    dokumen.

## 11. Mekanisme Pemisahan Data Resmi dan Simulasi

| Mekanisme | Model / field | Pengisian dan makna |
|---|---|---|
| Provenance record | `erpobe.akademik.fixture.source.source_type` | `_mark_source()` / `_mark_sources()` pada seeder merekam jenis sumber untuk record tertentu. Importer memakai `_register_source()` untuk data kurikulum dan RPS histori. Tidak setiap record otomatis mempunyai baris provenance |
| Asal nilai komponen | `erpobe.grade.komponen.origin` (`legacy`, `actual`, `simulated`) | Default model `actual`; generator nilai fixture mengisi `simulated`; method regenerasi hanya menulis nilai yang simulasi atau belum ada |
| Asal baris KRS | `erpobe.akademik.krs.line.origin` (`legacy`, `actual`, `simulated`) | `create()` memberi default `actual`; importer secara eksplisit memberi `simulated` pada baris histori yang dibuat |
| Asal nilai komponen di KHS | `erpobe.report.khs.komponen.origin` | Field related ke `grade_id.origin`, bukan provenance independen |
| Model tanpa origin | CPL, MK, CPMK, kurikulum, penawaran, KRS header, RPS, grade CPMK/MK/CPL dan header KHS | Jangan menyimpulkan actual atau simulasi dari ketiadaan field. Gunakan catatan fixture/provenance, relasi dan konteks pembentukan |

`origin=actual` bukan sinonim "kurikulum resmi", dan
`origin=simulated` hanya tersedia pada model yang mendefinisikan field tersebut.
Sebaliknya, `source_type=official` adalah label asal record pada model
provenance, bukan sertifikasi eksternal. Sebagai contoh, CPMK berstatus
`USULAN-OBE` tetap dibaca importer dari dokumen dan dapat dicatat official
berdasarkan sumber berkas, tetapi tingkat persetujuannya tetap usulan.

`_register_source()` menjaga konflik sumber; khusus MK, perubahan dari official
ke mixed mencatat bahwa tim pengampu/assignment mengajar disimulasikan.
Absennya baris `erpobe.akademik.fixture.source` bukan bukti bahwa record
tersebut resmi: XML bootstrap, beberapa baris grade turunan dan detail RPS
tidak semuanya ditandai satu per satu.

## 12. Validasi dan Konsistensi Data

- Importer menolak bagian/tabel wajib yang hilang atau kosong, serta menolak
  himpunan kode CPL yang tidak sesuai pemetaan klasifikasi internal.
- Kode CPL unik per prodi; kode CPMK unik dalam satu MK; identitas MK
  didefinisikan berdasarkan prodi dan identity key.
- Pemetaan CPMK harus merujuk ke MK dan CPL yang tersedia. Constraint model
  mengharuskan CPL/CPMK/MK pada mapping berada pada prodi yang sama.
- Importer memeriksa total bobot CPMK–MK dan komponen per MK sebesar 100%
  (toleransi 0,01); validator RPS juga memeriksa relasi bobot sebelum final.
  Pemeriksaan ini menjamin konsistensi aritmetika, bukan keabsahan isi usulan.
- KRS memiliki batas 24 SKS pada seeder dan model, satu MK per KRS, serta
  pemeriksaan rombel/prodi, prasyarat dan bentrok jadwal sesuai data yang ada.
- Nilai komponen dibatasi 0–100 dan unik per pasangan KRS line/komponen.
- KHS memiliki constraint unik mahasiswa/periode dan disinkronkan dari grade.
- Seeder memastikan jumlah 60 mahasiswa fixture per prodi dan menghentikan
  proses bila jumlah atau prodi tidak cocok.
- Tidak ada query database dilakukan pada audit ini. Karena itu constraints,
  kode loader, unit test, atau log lama bukan bukti bahwa suatu database
  tertentu berhasil memuat jumlah yang sama.

## 13. Referensi File dan Source Code

| File | Bagian yang dapat ditelusuri |
|---|---|
| [official_curriculum.py](../../models/official_curriculum.py#L19) | `PROGRAM_FILES`, parser `parse_cpls()`, `parse_courses()`, `parse_cpmks()`, mapping/bobot, `_load_all()`, `sync_academic_history()`, `import_one()` |
| [fixture_seeder.py](../../models/fixture_seeder.py#L16) | `PROGRAMS`, definisi seed, hook seeding, `_ensure_students()`, `_ensure_teachers()`, upsert, provenance, RPS dan generator nilai |
| [academic_fixture.py](../../models/academic_fixture.py#L1) | Model `erpobe.akademik.kurikulum` dan `erpobe.akademik.fixture.source` |
| [akademik_cpl.py](../../models/akademik_cpl.py#L4), [akademik_cpmk.py](../../models/akademik_cpmk.py#L4), [akademik_cpl_mk_cpmk.py](../../models/akademik_cpl_mk_cpmk.py#L4) | Master CPL/CPMK dan relasi pemetaan |
| [master_akademik.py](../../models/master_akademik.py#L10) | Master MK dan rombel |
| [master_user.py](../../models/master_user.py#L235) | Pembuatan akun fixture; model dosen/mahasiswa |
| [akademik_penawaran.py](../../models/akademik_penawaran.py#L6), [akademik_krs.py](../../models/akademik_krs.py#L6) | Relasi periode, penawaran, KRS, line KRS dan origin line |
| [akademik_rps.py](../../models/akademik_rps.py#L5) | RPS, CPMK/CPL, komponen, kegiatan dan rubrik |
| [grade.py](../../models/grade.py#L400), [grade_cpmk.py](../../models/grade_cpmk.py#L6), [grade_mk.py](../../models/grade_mk.py#L6), [grade_cpl.py](../../models/grade_cpl.py#L6) | Origin nilai komponen dan hasil CPMK/MK/CPL |
| [report_khs.py](../../models/report_khs.py#L8) | Pembentukan/sinkronisasi report KHS |
| [__manifest__.py](../../__manifest__.py#L35), [__init__.py](../../__init__.py#L7) | Daftar data modul dan hook post-install |
| [test_academic_fixture.py](../../tests/test_academic_fixture.py), [test_official_curriculum.py](../../tests/test_official_curriculum.py) | Ekspektasi uji fixture/importer; bukan bukti jumlah database saat audit |

## 14. Rekonsiliasi dengan Catatan Keterbatasan (Word)

Angka MK dan CPMK per prodi, serta jumlah dosen Industri (13), Elektro (14),
dan Manufaktur (14), **sama** pada Word dan teks audit. Perbedaan yang ada
bersifat penekanan/istilah, dan diselesaikan sebagai berikut.

| No | Topik | Catatan Word | Teks audit sebelumnya | Keputusan konsolidasi |
|---:|---|---|---|---|
| 1 | Status CPMK Sipil | CPMK dan pemetaan yang "belum tercantum secara lengkap" direkonstruksi (menyiratkan sebagian ada di sumber) | Semua baris CPMK/pemetaan pada keempat dokumen berstatus `USULAN-OBE` | Seluruh CPMK diperlakukan sebagai usulan/rekonstruksi. Dokumen tidak membedakan baris asli dan baris rekonstruksi, sehingga tidak bisa dipastikan bagian mana yang tercantum lengkap |
| 2 | Cakupan bagian "usulan" | Mencakup bobot CPL–CPMK, bobot CPMK–MK, dan komponen penilaian | Status `USULAN-OBE` eksplisit hanya untuk rumusan CPMK dan pemetaan | Mengikuti Word: bobot dan komponen juga usulan/rekonstruksi (Bagian 5.2) |
| 3 | Istilah "sumber resmi/tersedia" | Data kurikulum dan dosen "mengacu pada sumber yang tersedia/resmi" | "Resmi" hanya berarti dirujuk berkas repository; keaslian dan pengesahan tidak diverifikasi | Istilah Word dipertahankan dengan catatan bahwa keasliannya belum diverifikasi |
| 4 | Data dosen | Dosen Industri, Elektro, Manufaktur mengacu pada sumber; Sipil belum tersedia | Nama/bidang dari daftar hard-coded seeder; NIP, email, dan kontak seluruhnya simulasi | Identitas (nama/bidang) dari sumber; NIP, email, kontak, dan penugasan mengajar simulasi. Sipil: 6 nama simulasi. Asal nama pada `data_prodi.md` belum diverifikasi ulang terhadap data kepegawaian |
| 5 | Cakupan simulasi | RPS, tim pengajar, "informasi akademik operasional" | Rinci: 240 mahasiswa, KRS, nilai komponen, nilai CPMK/MK/CPL turunan, KHS, referensi RPS | Rincian audit menjadi penjelasan dari istilah "informasi akademik operasional" |
| 6 | Urutan prodi | Sipil, Industri, Elektro, Manufaktur | Sipil, Industri, Manufaktur, Elektro | Mengikuti urutan Word |

## 15. Kesimpulan

Data rujukan yang diimpor mencakup empat kurikulum, 36 CPL, 237 mata kuliah,
711 CPMK, 789 baris pemetaan CPL–CPMK, 789 bobot CPL–CPMK, 711 bobot CPMK–MK,
dan 948 spesifikasi komponen penilaian pada dokumen. Struktur kurikulum dan MK
mengacu pada dokumen; CPMK, pemetaan, pembobotan, dan komponen penilaian
bersifat usulan/rekonstruksi (`USULAN-OBE`) dan perlu dipertahankan sebagai
status saat menafsirkan hasil importer.

Fixture cohort mendefinisikan 240 mahasiswa simulasi angkatan 2022, 60 per
prodi, dibagi 30/30 ke rombel A/B. Dosen: 13 Industri, 14 Elektro, 14
Manufaktur mengacu pada sumber yang tersedia (kontak simulasi), sedangkan 6
dosen Sipil sepenuhnya simulasi. Riwayat KRS, RPS, nilai dan KHS berikutnya
dibentuk dari kombinasi cohort tersebut dengan kurikulum dan periode akademik,
sehingga merupakan data simulasi/turunan, bukan catatan resmi. Jumlah aktual
record database tidak diverifikasi.

Temuan audit utama:

1. Kode prodi pendek `IN/SI/MF/EL` pada XML berbeda bentuknya dari kode prodi
   pada dokumen. `PROGRAM_FILES` berisi kode kedua yang tidak dipakai importer;
   khusus Manufaktur `55205` dan Elektro `55203` berbeda dari kode dalam
   dokumen (berturut-turut `53201` dan `53814`). Importer mencari prodi melalui
   XML ID, tidak mengimpor kode identitas prodi.
2. Jumlah CPL pada dokumen saat ini adalah Sipil 9, Industri 11, Elektro 8,
   Manufaktur 8. Ringkasan lama `data_prodi.md` dan konstanta/fungsi legacy pada
   seeder memuat angka/isi berbeda untuk beberapa prodi dan bukan jalur sumber
   importer aktif.
3. Dokumentasi fixture lama menyebut dua CPMK dummy per MK dan 16 kegiatan
   mingguan untuk setiap RPS. Fungsi `_ensure_courses()` / `_ensure_rps()`
   yang membuat pola dummy tersebut tidak dipanggil oleh jalur loader aktif.
   Jalur aktif memakai CPMK dokumen; pengisian konten mingguan/rubrik lengkap
   secara eksplisit berada pada operasi semester 6, tidak pada helper RPS
   histori untuk semua semester.
4. Penjumlahan SKS semua baris mata kuliah berbeda dari total SKS lulus di
   identitas dokumen. Dokumen tidak menyediakan rekonsiliasi yang cukup untuk
   menyatakan penyebab atau memilih angka yang berwenang.
5. Database uji tidak diperiksa, dan proses fixture tidak dijalankan. Maka
   semua jumlah runtime dinyatakan belum terverifikasi pada database.

Sebelum data dipakai untuk penelitian atau pelaporan akademik, validasi dokumen
kurikulum, persetujuan CPMK/pemetaan/bobot/komponen, identitas prodi, data
dosen, serta provenance record terhadap sumber institusional yang berwenang.
