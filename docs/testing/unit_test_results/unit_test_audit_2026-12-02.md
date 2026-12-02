# ERPOBE Unit Test Audit — 2026-12-02

## Scope and findings

The audit used the current Odoo 19 implementation and the tests imported by
`tests/__init__.py` as the source of truth. The active suite contains eleven
test files; `test_official_curriculum.py` is active even though it was not in
the earlier ten-file summary.

- Faculty relations are derived through `prodi_id.fakultas_id`; the test now
  verifies the value on an actual `erpobe.akademik.mk.cpl` record.
- Weight validation returns per-group totals, differences, and `under`,
  `complete`, or `over` statuses. Draft incompleteness is valid; finalization
  still requires every applicable group to be complete.
- Finalizing an RPS before linking an offer is allowed only after the CPMK-to-MK,
  component-to-MK, and component-to-CPMK weights are complete.
- The semester-six importer preserves existing KRS lines and adds missing
  selected courses. Tests now allow valid legacy/current elective counts and
  credit totals while retaining mandatory-course, offered-course, and 24-SKS
  constraints.
- Student record-rule tests now verify both search visibility and that direct
  reads of another student's KHS detail raise `AccessError`.
- Portal tests use populated KHS details and an isolated teacher fixture with
  approved students and actual grades; they assert analysis content, course
  ordering, student ordering, and rendered grade values.
- The assistant tests already used Odoo 19's `group_ids` API and the current
  malformed-intent guard, so no change to that test file or production logic
  was needed.

No production business logic was changed, and no new test methods were added.

## Updated files

- `tests/test_official_curriculum.py`
- `tests/test_faculty_scope.py`
- `tests/test_weight_validation.py`
- `tests/test_rps_versioning.py`
- `tests/test_triton_workflows.py`
- This report

## Results

Historical figures supplied in the earlier report were 106 tests: 97 PASS,
6 FAIL, and 3 ERROR, against module version `19.0.2.8.0`. The current manifest
and test inventory differ (`19.0.2.13.0` and 150 active tests), so those figures
are reference-only and not directly comparable.

The local pre-fix reproduction of `test_official_curriculum.py` ran 21 tests
with 19 PASS, 2 FAIL, and 0 ERROR. Its failures were the stale semester-six
credit/elective assumptions; after updating those expectations to reflect
preserved KRS history and importer behavior, the final individual run passed
all 21 tests. See [baseline log](./baseline-official-curriculum-2026-12-02.log)
and [final log](./test_official_curriculum-2026-12-02-rerun.log).

| Test file | Tests | PASS | FAIL | ERROR | Final individual log |
|---|---:|---:|---:|---:|---|
| `test_academic_fixture.py` | 20 | 20 | 0 | 0 | [log](./test_academic_fixture-2026-12-02-corrected.log) |
| `test_official_curriculum.py` | 21 | 21 | 0 | 0 | [log](./test_official_curriculum-2026-12-02-rerun.log) |
| `test_faculty_scope.py` | 19 | 19 | 0 | 0 | [log](./test_faculty_scope-2026-12-02-corrected.log) |
| `test_demo_users.py` | 3 | 3 | 0 | 0 | [log](./test_demo_users-2026-12-02-corrected.log) |
| `test_import_export.py` | 12 | 12 | 0 | 0 | [log](./test_import_export-2026-12-02-corrected.log) |
| `test_ui_views.py` | 12 | 12 | 0 | 0 | [log](./test_ui_views-2026-12-02-corrected.log) |
| `test_weight_validation.py` | 11 | 11 | 0 | 0 | [log](./test_weight_validation-2026-12-02-corrected.log) |
| `test_rps_versioning.py` | 5 | 5 | 0 | 0 | [log](./test_rps_versioning-2026-12-02-corrected.log) |
| `test_triton_workflows.py` | 24 | 24 | 0 | 0 | [log](./test_triton_workflows-2026-12-02-final.log) |
| `test_academic_assistant.py` | 13 | 13 | 0 | 0 | [log](./test_academic_assistant-2026-12-02-corrected.log) |
| `test_audit_log.py` | 10 | 10 | 0 | 0 | [log](./test_audit_log-2026-12-02-corrected.log) |
| **Total individual runs** | **150** | **150** | **0** | **0** | |

The complete suite also finished with **150 tests, 150 PASS, 0 FAIL, 0 ERROR**.
The final Odoo run recorded 133.65 seconds for the post-test phase. Its log
starts at 08:19:11 and ends at 08:21:31 Odoo server time (15:19:11–15:21:31
WIB), approximately 140 seconds wall time.

- Full-suite log: [full-unit-tests-2026-12-02-final.log](./full-unit-tests-2026-12-02-final.log)
- Test database: `erpobe_unittest`
- Module upgrade: performed with `-u erpobe` as part of each valid individual
  run and the full-suite run.
- Database safety: every valid Odoo command specified `-d erpobe_unittest` and
  `--db-filter='^erpobe_unittest$'`. `erpobe_final` was not used.

## Nine previously reported issues

1. **Faculty relation:** confirmed against the current related field and
   verified on a real model relation; pass.
2. **Draft weight status:** assertions now check group totals, differences,
   draft status, and complete final totals; pass.
3. **RPS finalization before offer link:** the test now proves all three weight
   groups are complete before finalization; pass.
4. **Cross-student KRS/KHS access:** the other student's KRS and component
   detail are not searchable; direct reads raise `AccessError`; pass.
5. **KHS report:** the fixture must include an available graded course; both
   HTML content and PDF output were checked; pass.
6. **Lecturer analysis:** actual CPMK and CPL data plus cohort/rombel filters
   are checked; pass.
7. **Lecturer listing and grade detail:** the test creates two assigned
   classes, approved students, a final RPS, and actual grades; sort order and
   visible values are checked; pass.
8. **Assistant context/unknown intent:** current type guard is exercised with
   malformed list/dict values; pass.
9. **Assistant model access:** user creation uses Odoo 19 `group_ids`, and
   denied model access is asserted; pass.

## Remaining log observations

There are no remaining unittest FAIL or ERROR results. The Odoo log does
contain expected database constraint errors when tests deliberately submit
out-of-range grades. It also records read-only-cursor write attempts from
report-audit and PDF asset handling during `HttpCase` report requests. The
outer HTML/PDF report assertions still returned HTTP 200 and the KHS PDF
signature check passed, although some internal PDF asset requests logged HTTP
500. These test-harness log errors are not unittest errors; production behavior
was not separately exercised, and no production workaround was applied.

An initial runner attempt used the wrong database role and then omitted the
custom addons path, resulting in zero executed tests. Those attempts are
excluded from the results above. All reported runs used the corrected command
configuration.

## Commands used for final runs

Each individual file was run separately with the following command shape,
using the corresponding test file and log path:

```bash
python3 /home/sesa/odoo-dev/odoo19/odoo-bin \
  --config=/home/sesa/odoo-dev/odoo19/debian/odoo.conf \
  --db_user=sesa \
  --addons-path=/home/sesa/odoo-dev/odoo19/odoo/addons,/home/sesa/odoo-dev/odoo19/addons,/home/sesa/.local/share/Odoo/addons/19.0,/home/sesa/odoo-dev/custom-odoo19/custom_module \
  -d erpobe_unittest --db-filter='^erpobe_unittest$' \
  -u erpobe --test-enable \
  --test-file=/home/sesa/odoo-dev/custom-odoo19/custom_module/erpobe/tests/<test_file>.py \
  --stop-after-init \
  --logfile=/home/sesa/odoo-dev/custom-odoo19/custom_module/erpobe/docs/testing/unit_test_results/<log_file>.log
```

The full suite used the same command without `--test-file` and wrote to
`full-unit-tests-2026-12-02-final.log`.
