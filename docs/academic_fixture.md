# Academic fixture data

> Status: active. A post-install hook loads the optional 2022 demo fixture once.

The bootstrap XML defines `erpobe.fixture.seed_enabled=True` for a new
database. After a successful first install, `post_init_hook` checks that flag,
creates the demo cohort fixture, imports curriculum data, and fills its
semester 1-8 history. `post_init_hook` runs only during module installation;
normal module upgrades do not rerun this initialization. The database parameter
`erpobe.fixture.academic_history_initialized` records completion.

The fixture includes simulated academic records and is not official university
data. The existing cohort bootstrap creates demo student identities before the
history generator runs. `sync_academic_history` itself only selects students
already present with cohort 2022 and does not create student identities.

The first-install demo bootstrap suppresses general CRUD audit events for
fixture-generated records to avoid a separate log operation for every row.
Component-grade creation and correction history remains recorded in
`erpobe.grade.komponen.audit`; normal user operations retain general audit
logging.

## What is generated

`tools/generate_demo_data.py` writes the bootstrap XML files. The module data
loader calls `erpobe.fixture.seeder.load_2022_cohort`, which creates an
idempotent fixture for Teknik Industri, Teknik Elektro, Teknik Sipil, and
Teknik Manufaktur:

- 60 explicitly simulated students per program, with 30 assigned to each of
  the 2022 A/B rombels. Existing student identities are preserved when the
  cohort is extended.
- Teacher profiles based on the public-name summaries in
  `docs/data_prodi.md`: 13 for Industri, 14 for Elektro, 14 for Manufaktur,
  and 6 simulated profiles for Sipil. Muhamad Ali is one shared profile for
  Industri and Elektro. NIP and email values are simulated.
- Official curriculum and CPL masters imported from the four documents in
  `docs/kurikulum/`; the cohort seeder does not create simulated curriculum or
  CPL master records. The 2022 demo cohort is linked to the same-program
  `KUR-2025` record after import; that demo linkage does not claim the 2025
  curriculum applied historically to the 2022 cohort.
- Student KRS records, four assessment components, numeric component scores,
  computed CPMK/MK/CPL results, and KHS reports. Academic history and scores
  are simulated even when they reference official course and CPL masters.
- KRS and KHS history is created for semesters 1-8 using imported course master
  records and the cohort-year mapping.
- Two simulated CPMKs per course, linked directly to CPLs, and 16 weekly
  course-activity records mapped directly to CPMKs. Each RPS has component
  weights totaling 100% and component-to-CPMK allocations totaling 100%.
  Legacy sub-outcome records are not created or used by the current seeder. RPS weights and rubrics are
  marked final for testing, but this does not mean they were reviewed or
  approved by a program.

## Source and simulation boundaries

`docs/data_prodi.md` contains paraphrases and records limitations in the
public sources. Official curriculum and CPL masters are imported from the
program-specific documents in `docs/kurikulum/`. Demo student identities,
academic history, scores, indicators, rubrics, and generated RPS details are
simulated and are not official student or assessment records. Confirm source
documents with each program before using any information for academic
decisions, accreditation, or official reporting.

The admin-only **Sumber Data Fixture** menu exposes source type, note, and
reference URL for the fixture's source records. Grade values are generated
test measurements; they are not student records or official assessment data.

## Safety and repeatability

Generated records use `fixture_*` external IDs and are updated in place when
the seeder runs again. The seeder does not delete records or clean up unmarked
data. The initial demo fixture is enabled by default to match the current
development-fixture behavior. To skip it on a fresh install, set
`erpobe.fixture.seed_enabled=False` in the bootstrap XML before installing the
module. Upgrades do not run the install hook.
Explicit reruns should use the `erpobe.official.curriculum.sync_academic_history`
ORM method with `fill_missing`, `reconcile`, or `regenerate_demo`; do not reset
the initialized marker to cause an upgrade-time reseed.

Do not install this module in a production database while demo seeding is
enabled. Validate changes in a disposable database whose name starts with
`erpobe_test`. Reconcile or remove obsolete fixture records only through a
reviewed migration, never by deleting unrelated records.

The initial fixture load creates tens of thousands of assessment records and can
take several minutes. Run it from the Odoo CLI using `--stop-after-init`; do not
repeat it during an upgrade. Install logs report elapsed time separately for
cohort bootstrap, curriculum import, and academic-history/grade generation to
identify the slow phase.
