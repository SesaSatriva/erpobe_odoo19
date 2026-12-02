# Ringkasan Hasil Pengujian Black-Box

Laporan ini menggantikan ringkasan awal yang belum mencakup eksekusi semua skenario. Rincian hasil, metode, database, data uji, assertion, dan bukti per ID ada di [black-box-test-execution-log.md](./black-box-test-execution-log.md).

## Hasil terbaru

| Keterangan | Jumlah |
|---|---:|
| Total skenario | 42 |
| PASS pada tabel skenario | 42 |
| FAIL pada tabel skenario | 0 |
| BLOCKED pada tabel skenario | 0 |
| NOT TESTED pada tabel skenario | 0 |

Angka di atas merupakan status skenario BB-01 sampai BB-42, bukan hasil full-suite. Full-suite regresi yang dijalankan sebelum perbaikan test audit berisi 149 test: 3 failure, 0 error. Setelah perbaikan, targeted regression audit dan toleransi bobot menghasilkan 2 test, 0 failure/error. Dua test kurikulum kemudian dijalankan ulang secara terfokus dan tetap gagal (2 failure, 0 error); full-suite belum dijalankan ulang.

## Baseline dan status histori

Permintaan awal mencatat 11 PASS, 2 FAIL, 7 BLOCKED, dan 22 NOT TESTED. Tabel baseline historis yang tersedia saat audit mencatat 13 PASS dan 20 NOT TESTED. Semua 13 PASS historis dipertahankan; pembaruan per skenario dicatat pada [black_box_testing.md](./black_box_testing.md).

## Lingkungan

Pengujian yang mengubah data memakai database `erpobe_test_blackbox_20261202` atau `erpobe_test_blackbox_regression_20261202`. Browser berjalan pada port 8071 dan test runner memakai port 8072. Port 8069 tidak digunakan. Database `obe`, `erpobe_final`, dan `erpobe` tidak diubah.

## Temuan utama

- BB-41 dan BB-42 masing-masing lulus saat dijalankan individual.
- Validasi KRS, batas bobot RPS, toleransi desimal, nilai 0/100/-1/101, audit login, dan versioning telah diuji dengan TransactionCase.
- PDF diuji dari byte response aktual dan CSV diunduh lalu diparse.
- Nilai backend 80 menjadi 75 pada nilai CPMK, mata kuliah, dan CPL; HttpCase memverifikasi nilai 86,0% konsisten pada analitik, dashboard, dan detail portal.
- BB-39 memakai bukti integrasi pembuatan RPS dari penawaran. Tombol New daftar RPS nonaktif untuk akun browser yang digunakan; tidak diklaim sebagai browser CRUD.
- Dua assertion kurikulum semester 6 masih gagal pada full-suite dan reproduksi terfokus: satu menemukan course semester 3 pada penawaran yang dibandingkan dengan semester 6; satu menemukan dua elective pada fixture KRS meski assertion mengharapkan satu. Tidak ada data akademik yang dihapus dan tidak ada assertion yang dilemahkan.

## Referensi

- [Laporan lengkap](./black-box-testing-report.md)
- [Pemetaan skenario ke test/browser](./black-box-test-mapping.md)
- [Log eksekusi BB-01 sampai BB-42](./black-box-test-execution-log.md)
- [Tabel skenario](./black_box_testing.md)
