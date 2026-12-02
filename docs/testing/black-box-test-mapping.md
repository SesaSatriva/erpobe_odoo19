# Pemetaan Black-Box Testing ERP OBE TRITON

Dokumen ini memetakan setiap ID pada [black_box_testing.md](./black_box_testing.md) ke langkah browser atau test yang benar-benar dijalankan. Test ORM/HTTP dicatat sebagai test tersebut, bukan diklaim sebagai browser E2E.

## Database dan bukti

- Test transaksi dan browser CRUD: `erpobe_test_blackbox_20261202`.
- Full-suite regression dan test individual: `erpobe_test_blackbox_regression_20261202`.
- Server browser: `127.0.0.1:8071`; runner test: port alternatif `8072`. Port 8069 tidak digunakan oleh pengujian ini.
- Log test: [unit_test_results/](./unit_test_results/), termasuk focused regression, full regression, test BB-41/42 individual, audit/toleransi, dan browser E2E.
- Bukti historis untuk PASS awal tetap berada pada [black_box_testing.md](./black_box_testing.md) dan [bb-browser-e2e-2026-12-02.log](./unit_test_results/bb-browser-e2e-2026-12-02.log).

## Pemetaan ID

| ID | Test method atau langkah browser | Jenis | Fixture/data/assertion utama | Status |
|---|---|---|---|---|
| BB-01 | Browser login mahasiswa dan dashboard, bukti historis | Browser | Akun fixture valid; dashboard mahasiswa terbuka | PASS |
| BB-02 | Browser login dosen dan dashboard, bukti historis | Browser | Akun dosen fixture valid; ringkasan kelas tampil | PASS |
| BB-03 | Browser login dengan password salah | Browser | Pesan `Wrong login/password`; portal tidak terbuka | PASS |
| BB-04 | Browser logout portal lalu akses rute terlindungi | Browser | Sesi berakhir; dialihkan ke `/web/login` | PASS |
| BB-05 | Browser mahasiswa membuka `/my/kelas`, bukti historis | HTTP/browser | HTTP 403 untuk akun tanpa profil dosen | PASS |
| BB-06 | Browser `/my/triton` sebagai mahasiswa, bukti historis | Browser | Ringkasan hanya milik mahasiswa aktif | PASS |
| BB-07 | Browser `/my/triton` sebagai dosen, bukti historis | Browser | Ringkasan kelas dosen aktif | PASS |
| BB-08 | Browser `/my/krs`, bukti historis | Browser | Status KRS dan total SKS milik akun aktif | PASS |
| BB-09 | `TestTritonKrsWorkflows.test_krs_accepts_valid_course_and_updates_sks` | TransactionCase | Baris KRS berbasis penawaran; total SKS sama dengan 3 | PASS |
| BB-10 | `TestTritonKrsWorkflows.test_sks_limit_is_enforced` | TransactionCase | Penawaran 25 SKS ditolak dengan `ValidationError` | PASS |
| BB-11 | `TestTritonKrsWorkflows.test_schedule_conflict_is_rejected` | TransactionCase | Jadwal Senin 08.00-10.00 bentrok dengan 09.00-11.00 | PASS |
| BB-12 | `TestTritonKrsWorkflows.test_unsatisfied_prerequisite_is_rejected` | TransactionCase | KRS mata kuliah lanjutan tanpa prasyarat ditolak | PASS |
| BB-13 | `TestTritonKrsWorkflows.test_advisor_approval_and_rejection_require_submission` | TransactionCase | Submit/approve dan reject dengan alasan; status diverifikasi | PASS |
| BB-14 | Browser `/my/khs`, bukti historis | Browser | Transkrip, filter, paginasi, dan nilai fixture | PASS |
| BB-15 | Browser `/my/mata-kuliah`, bukti historis | Browser | Data belum lengkap tidak dinyatakan lulus | PASS |
| BB-16 | Browser `/my/capaian-cpl`, bukti historis | Browser | Capaian CPL pribadi dan pembatasan kepemilikan | PASS |
| BB-17 | Browser `/my/mata-kuliah`, bukti historis | Browser | Mata kuliah dan komponen nilai mahasiswa | PASS |
| BB-18 | Browser `/my/rps`, bukti historis | Browser | Daftar RPS pada penawaran dosen | PASS |
| BB-19 | `TestErpObeRpsVersioning.test_rps_can_finalize_before_offer_link`; `TestTritonKrsWorkflows.test_cpl_and_ipk_are_calculated_from_weighted_grade_data` | TransactionCase/integration | Bobot lengkap; finalisasi mengubah status ke `final` | PASS |
| BB-20 | `TestErpObeWeightValidation.test_component_course_weight_must_total_one_hundred`; `test_incomplete_or_excess_component_allocation_blocks_finalization` | TransactionCase | Total kurang/lebih; status under/over dan finalisasi ditolak | PASS |
| BB-21 | `TestErpObeWeightValidation.test_rps_finalization_observes_decimal_tolerance` | TransactionCase | Total 99,99% dan 100,01% final; 100,011% ditolak | PASS |
| BB-22 | HTTP `/my/kelas/<id>/nilai`, bukti historis | HTTP | RPS belum final menghasilkan HTTP 422 | PASS |
| BB-23 | `TestTritonKrsWorkflows.test_component_grade_accepts_bounds_and_rejects_out_of_range` | TransactionCase | Nilai komponen 0 diterima | PASS |
| BB-24 | `TestTritonKrsWorkflows.test_component_grade_accepts_bounds_and_rejects_out_of_range` | TransactionCase | Nilai komponen 100 diterima | PASS |
| BB-25 | `TestTritonKrsWorkflows.test_component_grade_accepts_bounds_and_rejects_out_of_range` | TransactionCase/database constraint | -1 dan 101 menghasilkan `CheckViolation` constraint nilai 0-100 | PASS |
| BB-26 | Browser `/perbandingan-cpl`, bukti historis | Browser/HTTP | Filter dan agregat publik; tidak memuat identitas mahasiswa | PASS |
| BB-27 | HTTP GET `/perbandingan-cpl.csv` dan parse response | HTTP | Status 200, Content-Disposition, CSV dibaca dan header diperiksa | PASS |
| BB-28 | HTTP GET report PDF dan browser fetch authenticated | HTTP/browser | `application/pdf`, signature `%PDF-`, body aktual 1.338.448 byte | PASS |
| BB-29 | `TestErpObeAuditLog.test_authentication_success_and_failed` | TransactionCase/independent cursor | Login berhasil/gagal; event ada dan password tidak tersimpan | PASS |
| BB-30 | `TestTritonPublicRoutes.test_teacher_analysis_shows_cpmk_cpl_and_cohort_filters` | HttpCase/integration | Nilai 86,0% konsisten pada analitik, dashboard, detail MK, dan detail CPL | PASS |
| BB-31 | `TestTritonKrsWorkflows.test_cpl_and_ipk_are_calculated_from_weighted_grade_data`; BB-30 HTTP fixture | TransactionCase/HttpCase | Nilai CPMK 80,0 lalu 75,0; fixture portal 86,0% | PASS |
| BB-32 | `TestTritonKrsWorkflows.test_cpl_and_ipk_are_calculated_from_weighted_grade_data`; BB-30 HTTP fixture | TransactionCase/HttpCase | Nilai MK 80,0 lalu 75,0; fixture portal 86,0% | PASS |
| BB-33 | `TestTritonKrsWorkflows.test_cpl_and_ipk_are_calculated_from_weighted_grade_data`; BB-30 HTTP fixture | TransactionCase/HttpCase | Nilai CPL 80,0 lalu 75,0; detail CPL 86,00% | PASS |
| BB-34 | `TestErpObeFacultyScope.test_duplicate_identifiers_and_angkatan_validation` | TransactionCase | NIP dan NIM duplikat ditolak | PASS |
| BB-35 | `TestErpObeFacultyScope.test_duplicate_identifiers_and_angkatan_validation` | TransactionCase | Kode MK `MKA` duplikat pada prodi yang sama ditolak | PASS |
| BB-36 | Browser create form `/odoo/action-218` | Browser CRUD | CPL `BBX-CPL-2026-001`, record ID 128, persisten setelah reload | PASS |
| BB-37 | Browser create form `/odoo/action-219` | Browser CRUD | CPMK `BBX-CPMK-2026-001`, ID 911, terkait MK uji ID 462 | PASS |
| BB-38 | Browser edit CPL ID 128; tambah kedua baris pemetaan; reload | Browser CRUD | Pemetaan CPMK berbobot 100% dan pemetaan MK persisten | PASS |
| BB-39 | `TestErpObeRpsVersioning.test_new_offer_requires_a_new_rps_review` | TransactionCase/integration | Alur penawaran membuat RPS baru dengan status `draft` dan periode yang sesuai | PASS |
| BB-40 | `TestErpObeRpsVersioning.test_copy_is_independent_and_final_source_is_read_only` | TransactionCase | Salinan `review`, versi 1, data sumber dan bobot salinan independen | PASS |
| BB-41 | `TestAcademicAssistantIntent.test_context_and_unknown_questions`, dijalankan individual | TransactionCase | Konteks tidak tepercaya/pertanyaan unknown tidak menghasilkan entitas yang tidak sah | PASS |
| BB-42 | `TestAcademicAssistantService.test_query_respects_model_access`, dijalankan individual | TransactionCase | Akses model tetap dibatasi dan assertion tidak dilemahkan | PASS |

## Batas pemetaan

- BB-36 sampai BB-38 adalah operasi CRUD yang benar-benar dilakukan melalui UI Odoo pada database pengujian; record uji tetap disimpan dan tidak dihapus.
- RPS tidak dapat dibuat melalui tombol New pada daftar `/odoo/action-223` karena tombol tersebut nonaktif untuk akun browser yang digunakan. BB-39 lulus melalui alur integrasi pembuatan RPS dari penawaran; hasil tersebut tidak diklaim sebagai browser CRUD.
- Pengujian TransactionCase berjalan dalam transaksi test dan tidak memakai record fixture pada database pengembangan.
