# Laporan Black-Box Testing ERP OBE TRITON

## Ringkasan eksekutif

Eksekusi terbaru mencakup seluruh skenario BB-01 sampai BB-42. Status dalam tabel skenario adalah 42 PASS, 0 FAIL, 0 BLOCKED, dan 0 NOT TESTED. Status PASS mengacu pada bukti skenario masing-masing, termasuk bukti historis yang dipertahankan dan hasil test/browser terbaru; itu tidak berarti full-suite regresi bebas kegagalan.

Full-suite pada database regresi menguji 149 test dan menghasilkan 3 failure, 0 error. Satu failure audit kemudian diperbaiki dan targeted regression terkait audit/toleransi lulus (2 test, 0 failure/error). Dua failure test kurikulum masih belum diselesaikan. Full-suite tidak dijalankan ulang setelah perbaikan audit; karena itu status regresi penuh setelah perbaikan belum terkonfirmasi.

## Rekapitulasi

| Ukuran | Hasil |
|---|---:|
| Skenario dalam tabel BB | 42 |
| Skenario dengan status PASS dan bukti yang dirujuk | 42 |
| FAIL/BLOCKED/NOT TESTED pada tabel skenario terbaru | 0 |
| Test dalam full-suite | 149 |
| Full-suite sebelum perbaikan audit | 3 failure, 0 error |
| Targeted regression audit + toleransi setelah perbaikan | 2 test, 0 failure, 0 error |
| Failure full-suite yang diketahui masih tersisa | 2 test kurikulum |

Baseline yang diterima menyebut 11 PASS, 2 FAIL, 7 BLOCKED, dan 22 NOT TESTED. Namun, tabel historis yang diperiksa sebelum pembaruan sudah mencatat 13 PASS dan 20 NOT TESTED. Tiga belas PASS historis tidak diubah; perbedaan baseline dicatat pada [tabel skenario](./black_box_testing.md).

## Lingkungan dan perlindungan database

- Database UI dan test terfokus: `erpobe_test_blackbox_20261202`.
- Database full-suite regression dan test individual: `erpobe_test_blackbox_regression_20261202`.
- Browser Odoo menggunakan port 8071; test runner menggunakan port alternatif 8072.
- Port 8069 tidak digunakan untuk pengujian ini.
- Database `obe`, `erpobe_final`, dan `erpobe` tidak digunakan untuk perubahan selama pekerjaan ini.
- Data CRUD browser memakai kode `BBX` dan tetap disimpan di database testing; data uji tidak dihapus.
- Test model/transaksi menggunakan transaksi Odoo dan fixture masing-masing test. Tidak ada reset data akademik produksi/pengembangan.

## Metode dan cakupan bukti

1. **Browser E2E:** login gagal, logout, portal, unduh PDF, dan operasi CRUD CPL/CPMK/pemetaan yang dapat dilakukan lewat UI.
2. **TransactionCase:** batas SKS, bentrok jadwal, prasyarat, persetujuan KRS, finalisasi RPS, toleransi bobot, batas nilai, duplikasi, versioning, dan perhitungan akademik.
3. **HTTP/HttpCase:** akses rute, CSV aktual, PDF aktual, analitik dan konsistensi nilai lintas respons portal.
4. **Integration:** alur nilai komponen ke CPMK, nilai mata kuliah, CPL, dashboard, detail mata kuliah, dan detail CPL.

Pemetaan method, skenario, database, dan rujukan bukti ada di [black-box-test-mapping.md](./black-box-test-mapping.md). Rincian data uji, expected, actual, assertion, status, serta masalah full-suite terdapat di [black-box-test-execution-log.md](./black-box-test-execution-log.md).

## Hasil penting

### BB-41 dan BB-42

- `TestAcademicAssistantIntent.test_context_and_unknown_questions`: dijalankan individual, 1 test lulus, 0 failure/error.
- `TestAcademicAssistantService.test_query_respects_model_access`: dijalankan individual, 1 test lulus, 0 failure/error.
- Perubahan perbaikan menjaga assertion context/unknown dan pembatasan akses model.

Bukti: [BB-41](./unit_test_results/bb-41-individual-verified-2026-12-02.log) dan [BB-42](./unit_test_results/bb-42-individual-verified-2026-12-02.log).

### KRS, RPS, dan nilai

Test KRS memverifikasi penambahan mata kuliah valid, batas SKS, bentrok jadwal, prasyarat, dan approval dosen wali. Test RPS memverifikasi total bobot lengkap, kurang/lebih, dan batas desimal: 99,99% dan 100,01% diterima, sedangkan 100,011% ditolak saat finalisasi.

Nilai komponen 0 dan 100 diterima; -1 dan 101 ditolak oleh constraint rentang. Test perhitungan backend memverifikasi perubahan nilai komponen dari 80 menjadi 75 tercermin pada nilai CPMK, MK, dan CPL. HttpCase menggunakan fixture terpisah dengan hasil 86,0% dan memeriksa nilai konsisten di analitik dosen, detail kelas, dashboard mahasiswa, detail mata kuliah, dan detail CPL. Fixture ini menguji output yang diketahui, namun dibuat per-test/kelas test; dokumen ini tidak mengklaim satu fixture database bersama yang dipakai oleh semua skenario.

### Browser dan unduhan

- Login password salah ditolak; logout mengakhiri sesi dan akses portal berikutnya dialihkan untuk autentikasi.
- PDF diuji melalui response dan byte body aktual: tipe `application/pdf`, signature `%PDF-`, dan body browser 1.338.448 byte.
- CSV diunduh melalui HTTP, body diparse, header serta baris data diperiksa.
- CPL/CPMK dan pemetaan dibuat lewat UI Odoo pada database testing dan diverifikasi setelah reload.
- Pembuatan RPS melalui tombol New pada daftar belum diuji lewat browser karena tombol nonaktif untuk akun yang digunakan. BB-39 PASS merujuk alur integrasi RPS baru yang dipicu dari penawaran, bukan klaim CRUD browser.

## Kegagalan regresi yang belum diselesaikan

Full-suite sebelum perbaikan audit mencatat:

1. `TestErpObeOfficialCurriculum.test_official_semester6_courses_are_all_offered_without_overloading_krs` - ada satu penawaran tambahan (course ID 21) dibanding set mata kuliah semester 6 yang diharapkan.
2. `TestErpObeOfficialCurriculum.test_semester6_recovery_has_rps_and_weights` - dua elective aktual ditemukan ketika assertion mengharapkan satu.
3. `TestErpObeAuditLog.test_authentication_success_and_failed` - transaksi/snapshot lama tidak melihat event login gagal yang dicatat lewat cursor terpisah. Event diverifikasi lewat koneksi baru; assertion kemudian diperbaiki agar membaca dengan cursor independen dan targeted run lulus.

Dua kegagalan kurikulum kemudian dijalankan ulang bersama secara terfokus pada database regresi: 2 test, 2 failure, 0 error. Kegagalan pertama adalah satu baris course ID 21 (Mekanika Tanah, semester 3) yang ada pada penawaran ketika test mengharapkan hanya course semester 6. Kegagalan kedua menemukan dua elective pada KRS fixture ketika assertion test mengharapkan satu; pemeriksaan read-only terhadap seed test juga menemukan KRS semester 6 21 SKS dengan dua elective. Keduanya memerlukan penentuan apakah penawaran lintas semester dan jumlah elective tersebut merupakan keadaan akademik sah atau fixture/assertion yang tidak konsisten.

Tidak ada assertion yang dilemahkan, dan tidak ada data akademik yang dihapus. Kegagalan dibiarkan FAIL sampai aturan kurikulum dan cakupan test ditetapkan, bukan dipaksa PASS. Karena full-suite belum diulang sesudah perbaikan audit, hasil keseluruhan regresi pascaperbaikan masih perlu konfirmasi. Bukti full-suite awal: [black-box-full-regression-clean-2026-12-02.log](./unit_test_results/black-box-full-regression-clean-2026-12-02.log); reproduksi terfokus: [black-box-curriculum-focused-rerun-2026-12-02.log](./unit_test_results/black-box-curriculum-focused-rerun-2026-12-02.log); bukti perbaikan terarah: [black-box-targeted-regression-verified-2026-12-02.log](./unit_test_results/black-box-targeted-regression-verified-2026-12-02.log).

## Batasan dan tindak lanjut

- Tidak ada satu fixture data akademik bersama yang secara literal dipakai ulang semua skenario; TransactionCase membangun record dalam transaksi test masing-masing. Angka dan hasil fixture yang dipakai untuk verifikasi numerik dicantumkan per test.
- RPS create belum dibuktikan melalui browser karena tombol New nonaktif; hasil test integrasi tidak disamakan dengan browser E2E.
- Perlu investigasi dua assertion kurikulum yang gagal tanpa menghapus/mengubah data seed untuk membuat suite hijau.
- Jalankan ulang full-suite pada database `erpobe_test` baru setelah perubahan test/fixture tersebut, dan simpan log baru. Jangan memakai database `obe`, `erpobe_final`, atau `erpobe`.

## Dokumen bukti terkait

- [Tabel skenario BB-01 sampai BB-42](./black_box_testing.md)
- [Pemetaan test dan skenario](./black-box-test-mapping.md)
- [Log eksekusi rinci](./black-box-test-execution-log.md)
- [Focused regression 102 test](./unit_test_results/black-box-focused-regression-verified-2026-12-02.log)
- [Full regression 149 test](./unit_test_results/black-box-full-regression-clean-2026-12-02.log)
- [Targeted audit dan toleransi bobot](./unit_test_results/black-box-targeted-regression-verified-2026-12-02.log)
- [Browser E2E](./unit_test_results/bb-browser-e2e-2026-12-02.log)
