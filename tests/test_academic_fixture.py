from types import SimpleNamespace
from unittest.mock import patch

from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged

from ..models.fixture_seeder import FIXTURE_SEED_VERSION, FIXTURE_SEED_VERSION_PARAM


@tagged("post_install", "-at_install")
class TestErpObeAcademicFixture(TransactionCase):
    PROGRAMS = {
        "ti": ("prodi_ti", 11, 13),
        "el": ("prodi_el", 8, 14),
        "mf": ("prodi_mf", 8, 14),
        "si": ("prodi_si", 9, 6),
    }

    def _fixture_records(self, model, prefix):
        data = self.env["ir.model.data"].sudo().search(
            [
                ("module", "=", "erpobe"),
                ("model", "=", model),
                ("name", "=like", f"{prefix}%"),
            ],
            order="name",
        )
        return self.env[model].sudo().browse(data.mapped("res_id")).exists()

    def _require_fixture(self):
        students = self._fixture_records(
            "erpobe.master.mahasiswa", "fixture_student_"
        )
        if not students:
            self.skipTest("Academic fixture data is not installed")
        return students

    def test_krs_selection_prioritizes_required_courses_and_caps_electives(self):
        seeder = self.env["erpobe.fixture.seeder"]

        def course(code, sks, group=None, choice_count=1):
            return {
                "spec": {"group": group, "choice_count": choice_count},
                "course": SimpleNamespace(kode_mk=code, name=code, sks=sks),
            }

        required = [course("WAJIB-01", 21)]
        electives = [
            course("PILIHAN-01", 4, "choice", 2),
            course("PILIHAN-02", 3, "choice", 2),
        ]
        selected = seeder._select_courses(required + electives, 0)

        self.assertEqual(
            [item["course"].kode_mk for item in selected],
            ["WAJIB-01", "PILIHAN-02"],
        )
        self.assertEqual(sum(item["course"].sks for item in selected), 24)

    def test_krs_selection_reports_mandatory_curriculum_over_limit(self):
        seeder = self.env["erpobe.fixture.seeder"]
        required = [
            {
                "spec": {"group": None},
                "course": SimpleNamespace(
                    kode_mk=f"WAJIB-{sks}",
                    name=f"Mata Kuliah {sks}",
                    sks=sks,
                ),
            }
            for sks in (13, 12)
        ]

        with self.assertRaisesRegex(
            ValidationError, "Konflik kurikulum.*25 SKS.*batas 24 SKS"
        ):
            seeder._select_courses(
                required,
                0,
                student=SimpleNamespace(nim="20220001"),
                program_name="Teknik Uji",
            )

    def test_completed_fixture_seed_skips_rebuild(self):
        seeder = self.env["erpobe.fixture.seeder"]
        self.assertTrue(seeder.load_2022_cohort())

    def test_full_history_dry_run_does_not_create_students_or_records(self):
        students_before = self.env["erpobe.master.mahasiswa"].sudo().search_count([])
        krs_before = self.env["erpobe.akademik.krs"].sudo().search_count([])
        result = self.env["erpobe.official.curriculum"].sudo().sync_academic_history(
            mode="dry_run",
            seed="2022",
        )
        self.assertEqual(
            students_before,
            self.env["erpobe.master.mahasiswa"].sudo().search_count([]),
        )
        self.assertEqual(
            krs_before,
            self.env["erpobe.akademik.krs"].sudo().search_count([]),
        )
        self.assertEqual(result["mode"], "dry_run")
        self.assertGreater(result["students"], 0)

    def test_initial_seed_respects_flag_and_install_marker(self):
        seeder = self.env["erpobe.fixture.seeder"].sudo()
        params = self.env["ir.config_parameter"].sudo()
        params.set_param("erpobe.fixture.seed_enabled", "False")
        params.set_param("erpobe.fixture.academic_history_initialized", "False")
        with patch.object(
            type(seeder),
            "_load_2022_cohort",
            side_effect=AssertionError("disabled seed must not create students"),
        ):
            self.assertFalse(seeder.load_2022_cohort_if_enabled())

        params.set_param("erpobe.fixture.seed_enabled", "True")
        params.set_param("erpobe.fixture.academic_history_initialized", "True")
        with patch.object(
            type(seeder),
            "_load_2022_cohort",
            side_effect=AssertionError("completed install seed must not rerun"),
        ):
            self.assertTrue(seeder.load_2022_cohort_if_enabled())

    def test_program_cohort_counts_and_student_isolation(self):
        students = self._require_fixture()
        self.assertEqual(len(students), 240)

        teachers = self._fixture_records("erpobe.master.dosen", "fixture_teacher_")
        self.assertEqual(len(teachers), 46)

        for slug, (prodi_xmlid, cpl_count, teacher_count) in self.PROGRAMS.items():
            prodi = self.env.ref(f"erpobe.{prodi_xmlid}")
            cohort = students.filtered(lambda student: student.prodi_id == prodi)
            fixture_cpls = self._fixture_records(
                "erpobe.akademik.cpl", f"fixture_cpl_{slug}_"
            )
            official_cpl_sources = self.env[
                "erpobe.akademik.fixture.source"
            ].sudo().search([
                ("record_model", "=", "erpobe.akademik.cpl"),
                ("source_type", "=", "official"),
            ])
            official_cpls = self.env["erpobe.akademik.cpl"].sudo().browse(
                official_cpl_sources.mapped("record_id")
            ).exists().filtered(lambda cpl: cpl.prodi_id == prodi)
            official_curriculum = self.env["erpobe.akademik.kurikulum"].sudo().search(
                [
                    ("prodi_id", "=", prodi.id),
                    ("kode", "=", "KUR-2025"),
                ],
                limit=1,
            )
            program_teachers = teachers.filtered(
                lambda teacher: prodi in teacher.prodi_ids
            )
            krs_records = self.env["erpobe.akademik.krs"].sudo().search(
                [("mahasiswa_id", "in", cohort.ids)]
            )
            self.assertEqual(len(cohort), 60)
            self.assertTrue(all(student.user_id for student in cohort))
            self.assertTrue(all(student.semester_saat_ini == 8 for student in cohort))
            self.assertTrue(official_curriculum)
            self.assertEqual(
                set(cohort.mapped("kurikulum_id").ids),
                {official_curriculum.id},
            )
            self.assertFalse(fixture_cpls)
            self.assertEqual(len(official_cpls), cpl_count)
            self.assertEqual(len(program_teachers), teacher_count)
            self.assertEqual(len(krs_records), 60 * 8)

    def test_force_cohort_seed_does_not_create_fixture_curriculum_or_cpl(self):
        xmlids = self.env["ir.model.data"].sudo()
        domains = [
            [
                ("module", "=", "erpobe"),
                ("model", "=", "erpobe.akademik.kurikulum"),
                ("name", "=like", "fixture_curriculum_%"),
            ],
            [
                ("module", "=", "erpobe"),
                ("model", "=", "erpobe.akademik.cpl"),
                ("name", "=like", "fixture_cpl_%"),
            ],
        ]
        before = [xmlids.search_count(domain) for domain in domains]

        self.env["erpobe.fixture.seeder"].sudo().with_context(
            force_fixture_seed=True
        ).load_2022_cohort()

        self.assertEqual(
            [xmlids.search_count(domain) for domain in domains],
            before,
        )

    def test_academic_history_uses_available_offers_and_krs_are_offer_backed(self):
        students = self._require_fixture()
        periods = self.env["erpobe.akademik.tahunajaran"].sudo().search([
            ("tahun_ajaran", "in", [
                "2022/2023",
                "2023/2024",
                "2024/2025",
                "2025/2026",
            ]),
        ])
        for student in students:
            krs_records = self.env["erpobe.akademik.krs"].sudo().search([
                ("mahasiswa_id", "=", student.id),
                ("penawaran_id.tahun_ajaran", "in", periods.ids),
            ])
            self.assertEqual(len(krs_records), 8)
            self.assertTrue(all(
                krs.total_sks <= krs.max_sks_allowed
                for krs in krs_records
            ))
            for line in krs_records.line_ids:
                self.assertTrue(line.penawaran_line_id)
                self.assertTrue(line.matakuliah_id.identity_key)
                self.assertEqual(
                    line.penawaran_line_id.penawaran_id.prodi_id,
                    student.prodi_id,
                )

        ti_students = students.filtered(
            lambda student: student.prodi_id == self.env.ref("erpobe.prodi_ti")
        ).sorted("nim")
        own_student, other_student = ti_students[:2]
        visible_results = self.env["erpobe.grade.cpmk"].with_user(
            own_student.user_id
        ).search(
            [
                ("mahasiswa_id", "in", [own_student.id, other_student.id]),
            ]
        )
        self.assertTrue(visible_results)
        self.assertEqual(set(visible_results.mapped("mahasiswa_id").ids), {own_student.id})

    def test_fixture_seeder_does_not_create_unofficial_offers_or_krs(self):
        students = self._require_fixture()
        self.env["erpobe.fixture.seeder"].sudo().with_context(
            force_fixture_seed=True
        ).load_2022_cohort()

        fixture_data = self.env["ir.model.data"].sudo().search([
            ("module", "=", "erpobe"),
            "|",
            ("name", "=like", "fixture_offer%"),
            ("name", "=like", "fixture_krs%"),
        ])
        self.assertFalse(fixture_data)
        krs_records = self.env["erpobe.akademik.krs"].sudo().search([
            ("mahasiswa_id", "in", students.ids),
        ])
        self.assertTrue(krs_records)
        self.assertTrue(all(
            line.matakuliah_id.identity_key
            for line in krs_records.mapped("line_ids")
        ))

    def test_unavailable_civil_courses_do_not_change_existing_krs_or_khs(self):
        students = self._require_fixture()
        civil = self.env.ref("erpobe.prodi_si")
        civil_students = students.filtered(
            lambda student: student.prodi_id == civil
        )
        period = self.env["erpobe.akademik.tahunajaran"].sudo().search([
            ("tahun_ajaran", "=", "2024/2025"),
            ("semester", "=", "genap"),
        ], limit=1)
        krs_model = self.env["erpobe.akademik.krs"].sudo()
        semester6_krs = krs_model.search([
            ("mahasiswa_id", "in", civil_students.ids),
            ("penawaran_id.tahun_ajaran", "=", period.id),
        ], order="id")
        self.assertEqual(len(semester6_krs), len(civil_students))

        official_courses = self.env["erpobe.master.matakuliah"].sudo().search([
            ("prodi_id", "=", civil.id),
            ("semester", "=", 6),
            ("identity_key", "!=", False),
        ])
        mandatory_courses = official_courses.filtered(
            lambda course: "Pilihan" not in (course.status_mk or "")
        )
        self.assertEqual(sum(mandatory_courses.mapped("sks")), 21)
        mandatory_course_ids = set(mandatory_courses.ids)
        for krs in semester6_krs:
            self.assertLessEqual(krs.total_sks, 24)
            self.assertTrue(
                mandatory_course_ids
                <= set(krs.line_ids.mapped("matakuliah_id").ids)
            )

        placeholder_codes = (
            "SI-06-053",
            "SI-06-054",
            "SI-06-055",
            "SI-06-056",
        )
        course_model = self.env["erpobe.master.matakuliah"].sudo()
        offer_line_model = self.env["erpobe.akademik.penawaran.line"].sudo()
        krs_line_model = self.env["erpobe.akademik.krs.line"].sudo()
        khs_model = self.env["erpobe.report.khs"].sudo()
        grade_mk_model = self.env["erpobe.grade.mk"].sudo()
        grade_component_model = self.env["erpobe.grade.komponen"].sudo()
        khs_fields = (
            "mk_line_ids",
            "cpmk_line_ids",
            "cpl_line_ids",
            "komponen_line_ids",
        )

        def snapshot():
            all_krs = krs_model.search(
                [("mahasiswa_id", "in", students.ids)], order="id"
            )
            placeholder_courses = course_model.search([
                ("kode_mk", "in", placeholder_codes),
            ])
            placeholder_line_ids = offer_line_model.search([
                ("matakuliah_id", "in", placeholder_courses.ids),
            ]).ids
            semester6_line_ids = semester6_krs.line_ids.ids
            reports = khs_model.search([
                ("mahasiswa_id", "in", civil_students.ids),
                ("tahun_ajaran_id", "=", period.id),
            ])
            grades_mk = grade_mk_model.search([
                ("krs_line_id", "in", semester6_line_ids),
            ])
            grades_component = grade_component_model.search([
                ("krs_line_id", "in", semester6_line_ids),
            ])
            return {
                "krs": tuple(
                    (
                        krs.id,
                        krs.mahasiswa_id.id,
                        krs.penawaran_id.id,
                        krs.total_sks,
                        tuple(krs.line_ids.ids),
                    )
                    for krs in all_krs
                ),
                "placeholder_course_ids": tuple(placeholder_courses.ids),
                "placeholder_offer_line_ids": tuple(placeholder_line_ids),
                "khs": tuple(
                    (
                        report.id,
                        tuple(
                            (field, tuple(report[field].ids))
                            for field in khs_fields
                        ),
                    )
                    for report in reports
                ),
                "grade_mk": tuple(
                    sorted(
                        (
                            grade.id,
                            grade.nilai_mk,
                            grade.is_available,
                        )
                        for grade in grades_mk
                    )
                ),
                "grade_component": tuple(
                    sorted(
                        (
                            grade.id,
                            grade.nilai,
                            grade.origin,
                            grade.is_graded,
                        )
                        for grade in grades_component
                    )
                ),
            }

        initial = snapshot()
        seeder = self.env["erpobe.fixture.seeder"].sudo().with_context(
            force_fixture_seed=True
        )
        seeder.load_2022_cohort()
        after_first_seed = snapshot()
        seeder.load_2022_cohort()
        after_second_seed = snapshot()

        self.assertEqual(after_first_seed, initial)
        self.assertEqual(after_second_seed, initial)

    def test_academic_history_khs_is_per_period_and_idempotent(self):
        students = self._require_fixture()[:2]
        report_model = self.env["erpobe.report.khs"].sudo()
        source_grade_count = self.env["erpobe.grade.mk"].sudo().search_count([
            ("mahasiswa_id", "in", students.ids),
        ])

        report_model.action_generate_khs(students.ids)
        reports = report_model.search([
            ("mahasiswa_id", "in", students.ids),
        ], order="mahasiswa_id, tahun_ajaran_id")
        krs_records = self.env["erpobe.akademik.krs"].sudo().search([
            ("mahasiswa_id", "in", students.ids),
            ("state", "=", "approved"),
        ])
        expected_pairs = {
            (krs.mahasiswa_id.id, krs.penawaran_id.tahun_ajaran.id)
            for krs in krs_records
        }
        self.assertEqual(
            {
                (report.mahasiswa_id.id, report.tahun_ajaran_id.id)
                for report in reports
            },
            expected_pairs,
        )
        self.assertEqual(
            set(reports.mapped("mahasiswa_id").ids), set(students.ids)
        )

        detail_fields = (
            "mk_line_ids",
            "cpmk_line_ids",
            "cpl_line_ids",
            "komponen_line_ids",
        )
        first_ids = {
            report.id: {
                field_name: set(report[field_name].ids)
                for field_name in detail_fields
            }
            for report in reports
        }
        first_counts = {
            field_name: sum(len(report[field_name]) for report in reports)
            for field_name in detail_fields
        }

        report_model.action_generate_khs(students.ids)
        reports.invalidate_recordset(detail_fields)

        self.assertEqual(
            {
                report.id: {
                    field_name: set(report[field_name].ids)
                    for field_name in detail_fields
                }
                for report in reports
            },
            first_ids,
        )
        self.assertEqual(
            {
                field_name: sum(len(report[field_name]) for report in reports)
                for field_name in detail_fields
            },
            first_counts,
        )
        self.assertEqual(
            self.env["erpobe.grade.mk"].sudo().search_count([
                ("mahasiswa_id", "in", students.ids),
            ]),
            source_grade_count,
        )

    def test_academic_fixture_seeding_creates_scoped_admins_for_all_programs(self):
        self._require_fixture()
        self.env["erpobe.fixture.seeder"].load_2022_cohort()

        for slug, (prodi_xmlid, _, _) in self.PROGRAMS.items():
            prodi = self.env.ref(f"erpobe.{prodi_xmlid}")
            admins = prodi.user_ids.filtered(
                lambda user: user.has_group("erpobe.group_admin")
                and not user.has_group("erpobe.group_superadmin")
                and not user.has_group("base.group_system")
            )
            self.assertEqual(len(admins), 1)
            self.assertEqual(admins.erpobe_prodi_ids, prodi)
            self.assertTrue(
                admins.login
                in (
                    f"admin.{prodi.kode.lower()}",
                    f"admin.{prodi.kode.lower()}.p{prodi.id}",
                )
            )

    def test_reseeding_preserves_existing_student_and_lecturer_identities(self):
        students = self._require_fixture()
        student = students[0]
        student_values = {
            "name": "Nama Mahasiswa Manual",
            "nim": "MANUAL-IDENTITY-001",
            "email": "manual.student@example.test",
        }
        student.write(student_values)

        teacher = self._fixture_records(
            "erpobe.master.dosen", "fixture_teacher_"
        )[:1]
        teacher_values = {
            "name": "Nama Dosen Manual",
            "nip": "MANUAL-DOSEN-001",
            "email": "manual.lecturer@example.test",
        }
        teacher.write(teacher_values)

        self.env["erpobe.fixture.seeder"].with_context(
            force_fixture_seed=True
        ).load_2022_cohort()

        self.assertEqual(
            {field: student[field] for field in student_values},
            student_values,
        )
        self.assertEqual(
            {field: teacher[field] for field in teacher_values},
            teacher_values,
        )

    def test_official_rps_has_sixteen_weeks_and_complete_weights(self):
        self._require_fixture()
        validator = self.env["erpobe.weight.validation"]
        rps_records = self.env["erpobe.akademik.rps"].sudo().search([
            ("semester", "=", 6),
            ("matakuliah_id.identity_key", "!=", False),
        ])
        self.assertTrue(rps_records)
        for rps in rps_records:
            self.assertEqual(rps.status, "final")
            activities = rps.kegiatan_perkuliahan_ids
            self.assertEqual(len(activities), 16)
            self.assertTrue(all(activities.mapped("cpmk_id")))
            if rps.rps_komponen_ids:
                self.assertTrue(
                    all(
                        group["status"] == "complete"
                        for group in validator.get_rps_summary(rps)
                    )
                )

    def test_seeded_rps_uses_component_to_cpmk_allocations(self):
        self._require_fixture()
        rps = self.env["erpobe.akademik.rps"].sudo().search([
            ("semester", "=", 6),
            ("matakuliah_id.prodi_id", "=", self.env.ref("erpobe.prodi_ti").id),
            ("matakuliah_id.identity_key", "!=", False),
        ], limit=1)
        self.assertTrue(rps.rps_komponen_ids)
        self.assertTrue(
            rps.bobot_komponen_cpmk_ids.filtered("rps_komponen_id")
        )
        self.assertEqual(rps.status, "final")
        self.assertEqual(
            sum(rps.rps_komponen_ids.filtered("aktif").mapped("bobot")),
            100.0,
        )
        self.assertEqual(
            sum(rps.bobot_cpmk_mk_ids.mapped("bobot_cpmk_mk")),
            100.0,
        )
        active_components = rps.rps_komponen_ids.filtered("aktif")
        self.assertGreaterEqual(len(active_components), 4)
        self.assertTrue(all(active_components.mapped("tipe")))

    def test_official_krs_grades_are_component_level_and_results_are_available(self):
        students = self._require_fixture()
        grades = self.env["erpobe.grade.komponen"].sudo().search([
            ("mahasiswa_id", "in", students.ids),
            ("origin", "=", "simulated"),
            ("is_graded", "=", True),
        ])
        self.assertTrue(grades)
        self.assertTrue(all(0 <= score <= 100 for score in grades.mapped("nilai")))
        self.assertGreater(len(set(grades.mapped("nilai"))), 1)
        self.assertTrue(all(
            grade.krs_line_id
            and grade.krs_line_id.mahasiswa_id == grade.mahasiswa_id
            and grade.krs_line_id.matakuliah_id == grade.rps_id.matakuliah_id
            and grade.rps_komponen_id.rps_id == grade.rps_id
            and grade.rps_komponen_id.komponen_id == grade.komponen_id
            and grade.rps_komponen_id.tipe
            for grade in grades
        ))

        cpmk_results = self.env["erpobe.grade.cpmk"].sudo().search([
            ("mahasiswa_id", "in", students.ids),
            ("is_available", "=", True),
        ])
        course_results = self.env["erpobe.grade.mk"].sudo().search([
            ("mahasiswa_id", "in", students.ids),
            ("is_available", "=", True),
        ])
        cpl_results = self.env["erpobe.grade.cpl"].sudo().search([
            ("mahasiswa_id", "in", students.ids),
            ("is_available", "=", True),
        ])
        self.assertTrue(cpmk_results)
        self.assertTrue(course_results)
        self.assertTrue(cpl_results)
        self.assertTrue(all(0 <= score <= 100 for score in cpmk_results.mapped("nilai_cpmk")))
        self.assertTrue(all(0 <= score <= 100 for score in course_results.mapped("nilai_mk")))
        self.assertTrue(all(0 <= score <= 100 for score in cpl_results.mapped("nilai_cpl")))

        components = self._fixture_records(
            "erpobe.akademik.komponen", "fixture_component_"
        ) | self.env.ref("erpobe.komponen_kognitif") | self.env.ref(
            "erpobe.komponen_partisipatif"
        )
        self.assertTrue(all(component.tipe not in ("kognitif", "partisipatif") for component in components))

        cpl_sources = self.env["erpobe.akademik.fixture.source"].sudo().search([
            ("record_model", "=", "erpobe.akademik.cpl"),
            ("source_type", "=", "official"),
        ])
        official_cpls = self.env["erpobe.akademik.cpl"].sudo().browse(
            cpl_sources.mapped("record_id")
        ).filtered(
            lambda cpl: cpl.prodi_id in students.mapped("prodi_id")
        )
        for cpl in official_cpls:
            mappings = cpl.mk_mapping_ids
            self.assertTrue(mappings)
            mapped_course_ids = set(mappings.mapped("mk_id").ids)
            cpmk_course_ids = set(cpl.cpmk_mapping_ids.mapped("cpmk_id.mk_id").ids)
            self.assertTrue(mapped_course_ids <= cpmk_course_ids)
        self.assertNotIn(
            "bobot_mk_cpl",
            self.env["erpobe.akademik.mk.cpl"]._fields,
        )

    def test_official_calculation_uses_official_cpl_mapping_weights(self):
        students = self._require_fixture()
        component_grade = self.env["erpobe.grade.komponen"].sudo().search(
            [
                ("mahasiswa_id", "in", students.ids),
                ("origin", "=", "simulated"),
                ("is_graded", "=", True),
            ],
            limit=1,
        )
        rps = component_grade.rps_id
        cpmk = rps.cpmk_ids[0]
        allocations = rps.bobot_komponen_cpmk_ids.filtered(
            lambda line: line.cpmk_id == cpmk
            and line.rps_komponen_id.aktif
        )
        cpmk_result = self.env["erpobe.grade.cpmk"].sudo().search(
            [
                ("mahasiswa_id", "=", component_grade.mahasiswa_id.id),
                ("cpmk_id", "=", cpmk.id),
                ("krs_line_id", "=", component_grade.krs_line_id.id),
                ("rps_id", "=", rps.id),
            ],
            limit=1,
        )
        cpmk_scores = self.env["erpobe.grade.komponen"].sudo().search(
            [
                ("krs_line_id", "=", component_grade.krs_line_id.id),
                ("rps_id", "=", rps.id),
                ("rps_komponen_id", "in", allocations.mapped("rps_komponen_id").ids),
                ("is_graded", "=", True),
            ]
        )
        component_total = sum(
            score.nilai
            * score.rps_komponen_id.bobot
            * score.rps_komponen_id.allocation_ids.filtered(
                lambda line: line.cpmk_id == cpmk
            ).bobot_komponen_cpmk
            / 100
            for score in cpmk_scores
        )
        component_weight = sum(
            score.rps_komponen_id.bobot
            * score.rps_komponen_id.allocation_ids.filtered(
                lambda line: line.cpmk_id == cpmk
            ).bobot_komponen_cpmk
            / 100
            for score in cpmk_scores
        )
        self.assertEqual(
            cpmk_result.nilai_cpmk,
            round(component_total / component_weight, 2),
        )

        course_result = self.env["erpobe.grade.mk"].sudo().search(
            [
                ("mahasiswa_id", "=", component_grade.mahasiswa_id.id),
                ("mk_id", "=", rps.matakuliah_id.id),
                ("krs_line_id", "=", component_grade.krs_line_id.id),
                ("rps_id", "=", rps.id),
            ],
            limit=1,
        )
        course_scores = cpmk_result.search(
            [
                ("mahasiswa_id", "=", component_grade.mahasiswa_id.id),
                ("mk_id", "=", rps.matakuliah_id.id),
                ("krs_line_id", "=", component_grade.krs_line_id.id),
                ("rps_id", "=", rps.id),
                ("is_available", "=", True),
            ]
        )
        course_weights = {
            line.cpmk_id.id: line.bobot_cpmk_mk
            for line in rps.bobot_cpmk_mk_ids
        }
        expected_course = sum(
            result.nilai_cpmk * course_weights[result.cpmk_id.id]
            for result in course_scores
        ) / sum(course_weights[result.cpmk_id.id] for result in course_scores)
        self.assertEqual(course_result.nilai_mk, round(expected_course, 2))

        cpl = cpmk.cpl_mapping_ids[:1].cpl_id
        cpl_result = self.env["erpobe.grade.cpl"].sudo().search(
            [
                ("mahasiswa_id", "=", component_grade.mahasiswa_id.id),
                ("cpl_id", "=", cpl.id),
            ],
            limit=1,
        )
        cpl_mappings = cpl.cpmk_mapping_ids.filtered(
            lambda mapping: mapping.cpmk_id.prodi_id == cpl.prodi_id
            and (
                not cpl.mk_mapping_ids
                or mapping.cpmk_id.mk_id in cpl.mk_mapping_ids.mapped("mk_id")
            )
        )
        contributing_cpmks = self.env["erpobe.grade.cpmk"].sudo().search(
            [
                ("mahasiswa_id", "=", component_grade.mahasiswa_id.id),
                ("cpmk_id", "in", cpl_mappings.mapped("cpmk_id").ids),
                ("is_available", "=", True),
                ("rps_id.status", "=", "final"),
                ("krs_line_id.krs_id.state", "=", "approved"),
            ]
        )
        weighted_total = 0.0
        weight_total = 0.0
        for mapping in cpl_mappings:
            candidates = contributing_cpmks.filtered(
                lambda result: result.cpmk_id == mapping.cpmk_id
            )
            if not candidates:
                continue
            result = max(
                candidates,
                key=lambda grade: (
                    grade.nilai_cpmk,
                    grade.rps_id.id or 0,
                    grade.krs_line_id.id or 0,
                    grade.id,
                ),
            )
            weight = mapping.bobot_cpl_cpmk
            if weight <= 0:
                weight = next(
                    (
                        line.bobot_cpmk_mk
                        for line in result.rps_id.bobot_cpmk_mk_ids
                        if line.cpmk_id == mapping.cpmk_id
                    ),
                    0.0,
                )
            if weight > 0:
                weighted_total += result.nilai_cpmk * weight
                weight_total += weight
        expected_cpl = weighted_total / weight_total
        self.assertEqual(cpl_result.nilai_cpl, round(expected_cpl, 2))

    def test_fixture_seed_preserves_manually_entered_component_grades(self):
        self._require_fixture()
        grade = self.env["erpobe.grade.komponen"].sudo().search(
            [("origin", "=", "simulated"), ("is_graded", "=", True)],
            limit=1,
        )
        grade.write({"nilai": 91.0, "origin": "actual"})
        self.env["erpobe.fixture.seeder"].with_context(
            force_fixture_seed=True
        ).load_2022_cohort()
        self.assertEqual(grade.nilai, 91.0)
        self.assertEqual(grade.origin, "actual")

    def test_repeated_seed_does_not_duplicate_or_delete_history(self):
        students = self._require_fixture()
        rps_records = self.env["erpobe.akademik.rps"].sudo().search([
            ("semester", "=", 6),
            ("matakuliah_id.identity_key", "!=", False),
        ])
        krs_records = self.env["erpobe.akademik.krs"].sudo().search(
            [("mahasiswa_id", "in", students.ids)]
        )
        krs_lines = krs_records.mapped("line_ids")
        component_grades = self.env["erpobe.grade.komponen"].sudo().search(
            [("krs_line_id", "in", krs_lines.ids)]
        )
        before = {
            "rps": len(rps_records),
            "krs": len(krs_records),
            "krs_lines": len(krs_lines),
            "snapshots": sum(len(rps.rps_komponen_ids) for rps in rps_records),
            "allocations": sum(
                len(rps.bobot_komponen_cpmk_ids) for rps in rps_records
            ),
            "grades": len(component_grades),
            "audits": self.env["erpobe.grade.komponen.audit"].sudo().search_count(
                [("grade_id", "in", component_grades.ids)]
            ),
        }
        seeder = self.env["erpobe.fixture.seeder"]
        force_seeder = seeder.with_context(force_fixture_seed=True)
        self.assertTrue(force_seeder.load_2022_cohort())
        self.assertTrue(force_seeder.load_2022_cohort())
        after = {
            "rps": len(self.env["erpobe.akademik.rps"].sudo().search([
                ("semester", "=", 6),
                ("matakuliah_id.identity_key", "!=", False),
            ])),
            "krs": self.env["erpobe.akademik.krs"].sudo().search_count(
                [("mahasiswa_id", "in", students.ids)]
            ),
            "krs_lines": self.env["erpobe.akademik.krs.line"].sudo().search_count(
                [("krs_id.mahasiswa_id", "in", students.ids)]
            ),
            "snapshots": sum(
                len(rps.rps_komponen_ids)
                for rps in self.env["erpobe.akademik.rps"].sudo().search([
                    ("semester", "=", 6),
                    ("matakuliah_id.identity_key", "!=", False),
                ])
            ),
            "allocations": sum(
                len(rps.bobot_komponen_cpmk_ids)
                for rps in self.env["erpobe.akademik.rps"].sudo().search([
                    ("semester", "=", 6),
                    ("matakuliah_id.identity_key", "!=", False),
                ])
            ),
            "grades": self.env["erpobe.grade.komponen"].sudo().search_count(
                [("krs_line_id", "in", krs_lines.ids)]
            ),
            "audits": self.env["erpobe.grade.komponen.audit"].sudo().search_count(
                [("grade_id", "in", component_grades.ids)]
            ),
        }
        self.assertEqual(after, before)

    def test_cpl_uses_direct_cpmk_mapping_not_weight_rows(self):
        students = self._require_fixture()
        cpl_grades = self.env["erpobe.grade.cpl"].sudo().search(
            [("mahasiswa_id", "in", students.ids)]
        )
        mappings = self.env["erpobe.akademik.cpl.mk.cpmk"].sudo().search(
            [("cpl_id", "in", cpl_grades.mapped("cpl_id").ids)]
        )
        self.assertTrue(mappings)
        self.assertTrue(all(mappings.mapped("cpmk_id")))

        rps_records = self.env["erpobe.akademik.rps"].sudo().search([
            ("semester", "=", 6),
            ("matakuliah_id.identity_key", "!=", False),
        ])
        self.assertTrue(rps_records)
