# Log Eksekusi Black-Box Testing ERP OBE TRITON

Tanggal eksekusi: 2026-12-02.

## Lingkungan aman

| Tujuan | Database | Server/port | Catatan |
|---|---|---|---|
| Browser CRUD dan focused tests | `erpobe_test_blackbox_20261202` | Odoo `127.0.0.1:8071` | Data UI uji tersimpan; tidak dilakukan pembersihan data |
| Full-suite dan targeted regression | `erpobe_test_blackbox_regression_20261202` | Test runner port `8072` | Database baru dengan prefix `erpobe_test`; bukan salinan database pengembangan |
| Database yang dilindungi | `obe`, `erpobe_final`, `erpobe` | Tidak digunakan untuk penulisan | Tidak diubah oleh eksekusi ini |

Port 8069 tidak digunakan. Semua tes model dan integrasi menggunakan transaksi Odoo. Test UI menambahkan data dengan kode `BBX` yang unik pada database testing.

## Hasil tiap skenario

Hasil PASS historis BB-01, BB-02, BB-05 sampai BB-08, BB-14 sampai BB-18, BB-22, dan BB-26 dipertahankan dari bukti sebelumnya. Jumlah PASS historis pada tabel adalah 13, walaupun ringkasan awal menyebut 11; tidak ada hasil historis yang diturunkan.

| ID | Test method/langkah browser | Database | Data uji, expected, assertion | Hasil aktual dan bukti | Status |
|---|---|---|---|---|---|
| BB-01 | Browser login mahasiswa, dashboard (historis) | `erpobe` historis | Login fixture valid; dashboard mahasiswa diharapkan terbuka | Dashboard mahasiswa terbuka; bukti lama dipertahankan | PASS |
| BB-02 | Browser login dosen, dashboard (historis) | `erpobe` historis | Login dosen fixture valid; data dosen aktif diharapkan | Dashboard dosen terbuka dengan ringkasan kelas; bukti lama dipertahankan | PASS |
| BB-03 | Browser login dengan password salah | `erpobe_test_blackbox_20261202` | Kredensial mahasiswa valid dengan password salah; diharapkan ditolak dan portal tidak terbuka | UI menampilkan `Wrong login/password`, tetap pada login, tidak masuk portal; [browser log](./unit_test_results/bb-browser-e2e-2026-12-02.log) | PASS |
| BB-04 | Browser logout lalu buka rute portal terlindungi | `erpobe_test_blackbox_20261202` | Sesi mahasiswa aktif; diharapkan sesi berakhir dan dialihkan ke login | Logout dialihkan ke `/web/login`; rute portal berikutnya meminta autentikasi; [browser log](./unit_test_results/bb-browser-e2e-2026-12-02.log) | PASS |
| BB-05 | Akses `/my/kelas` oleh mahasiswa (historis) | `erpobe` historis | Mahasiswa mencoba endpoint khusus dosen; diharapkan 403 | Respons HTTP 403 sesuai bukti baseline | PASS |
| BB-06 | Browser dashboard mahasiswa (historis) | `erpobe` historis | Data mahasiswa aktif; tidak menampilkan ringkasan dosen lain | Dashboard menampilkan konteks akun mahasiswa sesuai baseline | PASS |
| BB-07 | Browser dashboard dosen (historis) | `erpobe` historis | Data dosen aktif dan kelas yang diampu | Dashboard menampilkan ringkasan dosen sesuai baseline | PASS |
| BB-08 | Browser `/my/krs` (historis) | `erpobe` historis | KRS fixture dan batas SKS | Status dan total SKS tampil sesuai baseline | PASS |
| BB-09 | `test_krs_accepts_valid_course_and_updates_sks` | `erpobe_test_blackbox_20261202` | Satu student, course 3 SKS, offer line, KRS; diharapkan line terbentuk dan total SKS 3 | Assertion line exists dan total SKS sama dengan course; focused run 102 test lulus; [focused log](./unit_test_results/black-box-focused-regression-verified-2026-12-02.log) | PASS |
| BB-10 | `test_sks_limit_is_enforced` | `erpobe_test_blackbox_20261202` | Course 25 SKS ditambahkan ke KRS baru; diharapkan `ValidationError` | `ValidationError` tertangkap; focused run lulus | PASS |
| BB-11 | `test_schedule_conflict_is_rejected` | `erpobe_test_blackbox_20261202` | Senin 08.00-10.00 dan 09.00-11.00; mata kuliah kedua diharapkan ditolak | `ValidationError` saat baris kedua dibuat; focused run lulus | PASS |
| BB-12 | `test_unsatisfied_prerequisite_is_rejected` | `erpobe_test_blackbox_20261202` | Mata kuliah lanjutan tanpa nilai lulus prasyarat | KRS ditolak dengan `ValidationError`; focused run lulus | PASS |
| BB-13 | `test_advisor_approval_and_rejection_require_submission` | `erpobe_test_blackbox_20261202` | KRS submitted; dosen wali approve dan reject dengan alasan | Status `approved` dan `rejected` diverifikasi; reject tanpa alasan ditolak; focused run lulus | PASS |
| BB-14 | Browser `/my/khs` (historis) | `erpobe` historis | Data KHS dan paginasi mahasiswa fixture | KHS tampil sesuai baseline | PASS |
| BB-15 | Browser `/my/mata-kuliah` (historis) | `erpobe` historis | Komponen nilai/RPS belum lengkap | Data belum lengkap tidak diklaim sebagai kelulusan | PASS |
| BB-16 | Browser `/my/capaian-cpl` (historis) | `erpobe` historis | CPL mahasiswa fixture | Hanya capaian pribadi tampil sesuai baseline | PASS |
| BB-17 | Browser `/my/mata-kuliah` (historis) | `erpobe` historis | Riwayat mata kuliah mahasiswa | Daftar dan komponen nilai tampil sesuai baseline | PASS |
| BB-18 | Browser `/my/rps` dosen (historis) | `erpobe` historis | RPS pada penawaran dosen | Daftar RPS tampil sesuai baseline | PASS |
| BB-19 | RPS finalisasi pada `test_rps_can_finalize_before_offer_link` dan `test_cpl_and_ipk_are_calculated_from_weighted_grade_data` | `erpobe_test_blackbox_20261202` | RPS review dengan seluruh bobot 100%; diharapkan final | `action_finalize` menghasilkan status `final`; focused run lulus | PASS |
| BB-20 | Test bobot RPS under/over | `erpobe_test_blackbox_20261202` | Total 99%, 90%, dan 120%; diharapkan status under/over dan finalisasi ditolak | Status summary cocok dan `UserError` tertangkap saat finalisasi; focused run lulus | PASS |
| BB-21 | `test_rps_finalization_observes_decimal_tolerance` | `erpobe_test_blackbox_regression_20261202` | Dua komponen masing-masing membentuk total 99,99%, 100,01%, 100,011%; tiap komponen tetap di rentang 0-100 | 99,99% dan 100,01% final; 100,011% berstatus over dan ditolak; targeted log 2 test lulus | PASS |
| BB-22 | HTTP `/my/kelas/<id>/nilai` (historis) | `erpobe` historis | RPS belum final | Respons HTTP 422 sesuai validasi yang diharapkan | PASS |
| BB-23 | `test_component_grade_accepts_bounds_and_rejects_out_of_range` | `erpobe_test_blackbox_20261202` | Nilai komponen 0 | Nilai 0 tersimpan dan sama dengan nilai input; focused run lulus | PASS |
| BB-24 | `test_component_grade_accepts_bounds_and_rejects_out_of_range` | `erpobe_test_blackbox_20261202` | Nilai komponen 100 | Nilai 100 tersimpan dan sama dengan nilai input; focused run lulus | PASS |
| BB-25 | `test_component_grade_accepts_bounds_and_rejects_out_of_range` | `erpobe_test_blackbox_20261202` | Nilai -1 dan 101 | Keduanya menimbulkan `CheckViolation` dengan constraint `erpobe_grade_komponen_nilai_range_constraint`; focused run lulus | PASS |
| BB-26 | Browser `/perbandingan-cpl` (historis) | `erpobe` historis | Data agregat publik dan empat prodi | Halaman tampil tanpa nama/NIM/nilai pribadi | PASS |
| BB-27 | HTTP GET `/perbandingan-cpl.csv` dan parser CSV | `erpobe_test_blackbox_20261202` | Unduhan agregat; diharapkan attachment CSV dengan header yang benar | Status 200, filename tepat, body dibaca sebagai CSV, header `Program Studi` dan baris data ada; focused run lulus | PASS |
| BB-28 | HTTP PDF report dan browser fetch | `erpobe_test_blackbox_20261202` | KHS mahasiswa yang terautentikasi | Response `application/pdf`, byte awal `%PDF-`; browser fetch menghasilkan body 1.338.448 byte; [browser log](./unit_test_results/bb-browser-e2e-2026-12-02.log) | PASS |
| BB-29 | `test_authentication_success_and_failed` | `erpobe_test_blackbox_regression_20261202` | Login benar/salah; assertion audit event dan password redaction | Test awal gagal membaca event dari transaksi lama; SQL baca independen mengonfirmasi row ada. Assertion diubah ke cursor independen dan targeted run menghasilkan 0 failure/error dari 2 test | PASS |
| BB-30 | `test_teacher_analysis_shows_cpmk_cpl_and_cohort_filters` | `erpobe_test_blackbox_20261202` | Satu fixture mahasiswa/KRS/RPS final/nilai 86 | Analitik, detail MK, dashboard, detail mata kuliah mahasiswa, dan detail CPL konsisten pada 86,0%/86,00%; focused run lulus | PASS |
| BB-31 | `test_cpl_and_ipk_are_calculated_from_weighted_grade_data` dan BB-30 | `erpobe_test_blackbox_20261202` | Komponen 80 lalu koreksi 75; fixture HTTP 86 | Nilai CPMK backend 80 lalu 75; fixture portal/analitik 86%; focused run lulus | PASS |
| BB-32 | `test_cpl_and_ipk_are_calculated_from_weighted_grade_data` dan BB-30 | `erpobe_test_blackbox_20261202` | Bobot CPMK-MK 100%; komponen 80 lalu 75 | Nilai MK backend 80 lalu 75; fixture portal/analitik 86%; focused run lulus | PASS |
| BB-33 | `test_cpl_and_ipk_are_calculated_from_weighted_grade_data` dan BB-30 | `erpobe_test_blackbox_20261202` | Pemetaan CPMK-CPL berbobot; nilai 80 lalu 75 | Nilai CPL backend 80 lalu 75; detail CPL 86,00%; focused run lulus | PASS |
| BB-34 | `test_duplicate_identifiers_and_angkatan_validation` | `erpobe_test_blackbox_20261202` | NIP dan NIM sudah digunakan | Pembuatan profil duplikat menghasilkan `ValidationError`; focused run lulus | PASS |
| BB-35 | `test_duplicate_identifiers_and_angkatan_validation` | `erpobe_test_blackbox_20261202` | Kode MK `MKA` duplikat pada prodi yang sama | Pembuatan mata kuliah ditolak dengan `ValidationError`; focused run lulus | PASS |
| BB-36 | Browser CPL create form `/odoo/action-218` | `erpobe_test_blackbox_20261202` | Kode `BBX-CPL-2026-001`, prodi SI, jenis Pengetahuan, deskripsi/indikator terisi | Save berhasil; record ID 128 tetap tampil setelah reload | PASS |
| BB-37 | Browser CPMK create form `/odoo/action-219` | `erpobe_test_blackbox_20261202` | CPMK `BBX-CPMK-2026-001`, terkait mata kuliah uji | Save berhasil; record ID 911 terkait mata kuliah ID 462 | PASS |
| BB-38 | Browser edit CPL ID 128, tambah pemetaan, reload | `erpobe_test_blackbox_20261202` | CPMK ID 911, bobot 100%, mata kuliah ID 462 | Kedua relasi tersimpan dan masih tampil setelah reload | PASS |
| BB-39 | `test_new_offer_requires_a_new_rps_review` | `erpobe_test_blackbox_20261202` | Penawaran baru dan mata kuliah valid | Alur pembuatan dari penawaran menghasilkan RPS `draft` pada periode baru. Tombol New daftar RPS langsung nonaktif untuk akun browser; browser CRUD langsung tidak diklaim | PASS |
| BB-40 | `test_copy_is_independent_and_final_source_is_read_only` | `erpobe_test_blackbox_20261202` | RPS final sumber dan penawaran target baru | Salinan status review versi 1; sumber tidak berubah dan bobot salinan terpisah; focused run lulus | PASS |
| BB-41 | `TestAcademicAssistantIntent.test_context_and_unknown_questions` individual | `erpobe_test_blackbox_regression_20261202` | Pertanyaan tanpa konteks dan pertanyaan unknown | 1 test lulus, 0 failure/error; [log BB-41](./unit_test_results/bb-41-individual-verified-2026-12-02.log) | PASS |
| BB-42 | `TestAcademicAssistantService.test_query_respects_model_access` individual | `erpobe_test_blackbox_regression_20261202` | Query terhadap model tanpa hak akses | 1 test lulus, 0 failure/error; [log BB-42](./unit_test_results/bb-42-individual-verified-2026-12-02.log) | PASS |

## Hasil full-suite dan analisis kegagalan

Full-suite dijalankan pada database baru `erpobe_test_blackbox_regression_20261202`: 149 test, 3 failure, 0 error. Satu failure adalah assertion BB-29 yang membaca event login gagal melalui snapshot transaksi lama; row yang sama ditemukan memakai cursor baru. Perbaikannya diuji ulang bersama test toleransi bobot: 2 test, 0 failure, 0 error.

Dua failure yang tersisa bukan skenario BB-01 sampai BB-42, tetapi tetap dilaporkan:

1. `TestErpObeOfficialCurriculum.test_official_semester6_courses_are_all_offered_without_overloading_krs`: assertion menemukan course tambahan ID 21 (Mekanika Tanah, semester 3) dalam penawaran yang dibandingkan dengan set course semester 6.
2. `TestErpObeOfficialCurriculum.test_semester6_recovery_has_rps_and_weights`: assertion mengharapkan satu elective pada KRS, tetapi fixture aktual berisi dua. Pemeriksaan SQL read-only pada database regression juga menemukan KRS semester 6 21 SKS dengan dua elective.

Kedua test dijalankan ulang bersama secara terfokus pada database regression dan kembali menghasilkan 2 failure, 0 error. Keduanya tidak dipaksa PASS dan tidak diperbaiki dengan menghapus/reset data akademik atau melemahkan assertion; aturan kurikulum/lingkup fixture perlu dipastikan dahulu. Detail full-suite ada pada [black-box-full-regression-clean-2026-12-02.log](./unit_test_results/black-box-full-regression-clean-2026-12-02.log), sedangkan reproduksi terfokus ada pada [black-box-curriculum-focused-rerun-2026-12-02.log](./unit_test_results/black-box-curriculum-focused-rerun-2026-12-02.log).
