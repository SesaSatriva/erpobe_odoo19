import uuid
from types import SimpleNamespace
from unittest.mock import patch

from odoo import Command
from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged

from ..models.cpl_classification import (
    CPL_CLASSIFICATION_REVIEW,
    CPL_CLASSIFICATIONS_BY_PROGRAM,
    classify_cpl,
)


@tagged("post_install", "-at_install")
class TestErpObeOfficialCurriculum(TransactionCase):
    def test_load_all_reads_each_document_once_per_run(self):
        loader = self.env["erpobe.official.curriculum"].sudo()
        original_read = type(loader)._read_document
        read_slugs = []

        def capture_read(importer, slug):
            read_slugs.append(slug)
            return original_read(importer, slug)

        with patch.object(type(loader), "_read_document", capture_read):
            loader.load_all()

        self.assertEqual(read_slugs, ["si", "ti", "mf", "el"])

    def test_imported_cpls_match_explicit_program_classifications(self):
        loader = self.env["erpobe.official.curriculum"].sudo()
        loader.load_all()
        programs = {
            "si": self.env.ref("erpobe.prodi_si"),
            "ti": self.env.ref("erpobe.prodi_ti"),
            "mf": self.env.ref("erpobe.prodi_mf"),
            "el": self.env.ref("erpobe.prodi_el"),
        }
        Cpl = self.env["erpobe.akademik.cpl"].sudo()
        official_cpl_ids = (
            self.env["erpobe.akademik.fixture.source"]
            .sudo()
            .search([
                ("record_model", "=", "erpobe.akademik.cpl"),
                ("source_type", "=", "official"),
            ])
            .mapped("record_id")
        )

        for program_slug, program in programs.items():
            expected = CPL_CLASSIFICATIONS_BY_PROGRAM[program_slug]
            records = Cpl.search([
                ("prodi_id", "=", program.id),
                ("id", "in", official_cpl_ids),
            ])
            records_by_code = {record.kode_cpl: record for record in records}
            self.assertEqual(set(records_by_code), set(expected))
            for cpl_code, expected_type in expected.items():
                self.assertEqual(
                    records_by_code[cpl_code].jenis_cpl,
                    classify_cpl(program_slug, cpl_code),
                )
                self.assertEqual(records_by_code[cpl_code].jenis_cpl, expected_type)
                self.assertEqual(
                    (program_slug, cpl_code) in CPL_CLASSIFICATION_REVIEW,
                    expected_type == "lainnya",
                )

    def test_unreviewed_cpl_codes_fail_instead_of_defaulting(self):
        with self.assertRaises(ValidationError):
            classify_cpl("mf", "CPL-BARU")

    def test_cpl_type_has_no_silent_fallback_default(self):
        self.assertFalse(
            self.env["erpobe.akademik.cpl"]._fields["jenis_cpl"].default
        )

    def test_electives_are_selected_per_student_and_within_limit(self):
        importer = self.env["erpobe.official.curriculum"]
        mandatory = [
            SimpleNamespace(id=1, identity_key="required", sks=17),
        ]
        electives = [
            SimpleNamespace(
                id=index,
                identity_key=f"elective-{index}",
                sks=2,
            )
            for index in range(2, 6)
        ]
        students = [
            SimpleNamespace(nim=f"SIM-TI-2022-{index:03d}")
            for index in range(1, 10)
        ]

        selected_by_student = {
            student.nim: importer._select_student_krs_courses(
                student, mandatory, electives, elective_count=1
            )
            for student in students
        }

        for student in students:
            selected = selected_by_student[student.nim]
            self.assertIn(mandatory[0], selected)
            self.assertLessEqual(sum(course.sks for course in selected), 24)
            self.assertEqual(len(selected), 2)
            self.assertEqual(
                selected,
                importer._select_student_krs_courses(
                    student, mandatory, electives, elective_count=1
                ),
            )
        self.assertGreater(
            len({
                tuple(course.id for course in selected)
                for selected in selected_by_student.values()
            }),
            1,
        )
        two_electives_selected = importer._select_student_krs_courses(
            students[0],
            mandatory,
            electives[:2],
            elective_count=2,
        )
        self.assertEqual(len(two_electives_selected), 2)

    def test_fixture_elective_count_is_configurable_and_invalid_values_fail(self):
        importer = self.env["erpobe.official.curriculum"]
        parameter = self.env["ir.config_parameter"].sudo()
        key = "erpobe.fixture.elective_krs_count"

        parameter.set_param(key, "1")
        self.assertEqual(importer._fixture_elective_selection_count(), 1)
        parameter.set_param(key, "2")
        self.assertEqual(importer._fixture_elective_selection_count(), 2)
        parameter.set_param(key, "invalid")
        with self.assertRaises(ValidationError):
            importer._fixture_elective_selection_count()

    def _create_importer_student(self, prodi_xmlid):
        prodi = self.env.ref("erpobe.%s" % prodi_xmlid)
        rombel = self.env["erpobe.master.rombel"].sudo().search([
            ("prodi_id", "=", prodi.id),
            ("angkatan", "=", 2022),
            ("name", "=", "A"),
        ], limit=1)
        self.assertTrue(rombel)
        suffix = uuid.uuid4().hex[:10]
        partner = self.env["res.partner"].sudo().create({
            "name": "KHS Import Test %s" % suffix,
            "email": "khs-import-%s@example.test" % suffix,
        })
        return self.env["erpobe.master.mahasiswa"].sudo().create({
            "partner_id": partner.id,
            "nim": "KHS-IMPORT-%s" % suffix.upper(),
            "rombel_id": rombel.id,
        })

    def test_demo_students_are_2022_two_classes_minimum_30(self):
        programs = {
            "Teknik Sipil": self.env.ref("erpobe.prodi_si"),
            "Teknik Industri": self.env.ref("erpobe.prodi_ti"),
            "Teknik Manufaktur": self.env.ref("erpobe.prodi_mf"),
            "Teknik Elektro": self.env.ref("erpobe.prodi_el"),
        }
        for name, prodi in programs.items():
            rombels = self.env["erpobe.master.rombel"].sudo().search([
                ("prodi_id", "=", prodi.id),
                ("angkatan", "=", 2022),
            ])
            for rombel in rombels.filtered(lambda r: r.name in ("A", "B")):
                count = self.env["erpobe.master.mahasiswa"].sudo().search_count([
                    ("rombel_id", "=", rombel.id),
                ])
                self.assertGreaterEqual(count, 30, "%s kelas %s" % (name, rombel.name))

    def test_official_master_counts_match_documents(self):
        expected = {"si": (56, 9, 168), "ti": (64, 11, 192),
                    "mf": (55, 8, 165), "el": (62, 8, 186)}
        expected_semesters = {
            "si": [(8, 20), (8, 20), (8, 20), (9, 21), (8, 20), (9, 21), (5, 18), (1, 8)],
            "ti": [(9, 20), (8, 20), (10, 20), (8, 19), (11, 20), (10, 21), (6, 20), (2, 10)],
            "mf": [(8, 20), (8, 20), (9, 23), (9, 22), (9, 22), (8, 19), (3, 14), (1, 8)],
            "el": [(8, 20), (9, 20), (9, 21), (10, 21), (10, 21), (8, 16), (6, 16), (2, 14)],
        }
        expected_optional = {
            "si": [0, 0, 0, 0, 0, 0, 0, 0],
            "ti": [0, 0, 0, 0, 0, 2, 2, 0],
            "mf": [0, 0, 0, 0, 0, 2, 0, 0],
            "el": [0, 0, 0, 0, 0, 3, 2, 0],
        }
        program_files = {
            "si": "prodi_si", "ti": "prodi_ti",
            "mf": "prodi_mf", "el": "prodi_el",
        }
        source_model = self.env["erpobe.akademik.fixture.source"].sudo()

        def officially_sourced_count(model_name, prodi):
            sources = source_model.search([
                ("record_model", "=", model_name),
                ("source_type", "=", "official"),
            ])
            records = self.env[model_name].sudo().browse(
                sources.mapped("record_id")
            ).exists()
            return len(records.filtered(lambda record: record.prodi_id == prodi))

        for slug, xmlid in program_files.items():
            prodi = self.env.ref("erpobe.%s" % xmlid)
            course_count = self.env[
                "erpobe.master.matakuliah"
            ].sudo().search_count([
                ("prodi_id", "=", prodi.id),
                ("identity_key", "!=", False),
            ])
            cpl_count = officially_sourced_count(
                "erpobe.akademik.cpl", prodi
            )
            cpmk_count = officially_sourced_count(
                "erpobe.akademik.cpmk", prodi
            )
            self.assertEqual(course_count, expected[slug][0])
            self.assertEqual(cpl_count, expected[slug][1])
            self.assertEqual(cpmk_count, expected[slug][2])
            courses = self.env["erpobe.master.matakuliah"].sudo().search([
                ("prodi_id", "=", prodi.id),
                ("identity_key", "!=", False),
            ])
            for semester, (expected_count, expected_sks) in enumerate(
                expected_semesters[slug], start=1
            ):
                semester_courses = courses.filtered(
                    lambda course: course.semester == semester
                )
                self.assertEqual(len(semester_courses), expected_count)
                self.assertEqual(sum(semester_courses.mapped("sks")), expected_sks)
                self.assertEqual(
                    len(semester_courses.filtered(
                        lambda course: "Pilihan" in (course.status_mk or "")
                    )),
                    expected_optional[slug][semester - 1],
                )

    def test_official_semester6_courses_are_all_offered_without_overloading_krs(self):
        self.env["erpobe.official.curriculum"].sudo().load_all()
        period = self.env["erpobe.akademik.tahunajaran"].sudo().search([
            ("tahun_ajaran", "=", "2024/2025"),
            ("semester", "=", "genap"),
        ], limit=1)
        Course = self.env["erpobe.master.matakuliah"].sudo()
        Offer = self.env["erpobe.akademik.penawaran"].sudo()
        Krs = self.env["erpobe.akademik.krs"].sudo()
        expected_krs_sks = {
            "si": {21},
            "ti": {19, 21},
            "mf": {17, 19},
            "el": {12, 14},
        }
        expected_elective_counts = {
            "si": {0},
            "ti": {1, 2},
            "mf": {1, 2},
            "el": {1, 2},
        }
        for slug, xmlid in (
            ("si", "prodi_si"),
            ("ti", "prodi_ti"),
            ("mf", "prodi_mf"),
            ("el", "prodi_el"),
        ):
            prodi = self.env.ref("erpobe.%s" % xmlid)
            courses = Course.search([
                ("prodi_id", "=", prodi.id),
                ("semester", "=", 6),
                ("identity_key", "!=", False),
            ])
            offer = Offer.search([
                ("tahun_ajaran", "=", period.id),
                ("prodi_id", "=", prodi.id),
            ], limit=1)
            self.assertTrue(courses)
            self.assertEqual(
                set(offer.line_ids.mapped("matakuliah_id").ids),
                set(courses.ids),
            )
            self.assertEqual(
                sum(offer.line_ids.mapped("matakuliah_id.sks")),
                sum(courses.mapped("sks")),
            )
            krs_records = Krs.search([
                ("mahasiswa_id.prodi_id", "=", prodi.id),
                ("penawaran_id", "=", offer.id),
            ])
            self.assertTrue(krs_records)
            self.assertTrue(all(krs.total_sks <= 24 for krs in krs_records))
            self.assertEqual(
                {krs.total_sks for krs in krs_records},
                expected_krs_sks[slug],
            )
            mandatory = courses.filtered(
                lambda course: "Pilihan" not in (course.status_mk or "")
            )
            electives = courses.filtered(
                lambda course: "Pilihan" in (course.status_mk or "")
            )
            selected_elective_combinations = set()
            self.assertTrue(all(
                set(mandatory.ids) <= set(krs.line_ids.mapped("matakuliah_id").ids)
                for krs in krs_records
            ))
            for krs in krs_records:
                self.assertTrue(all(line.origin == "simulated" for line in krs.line_ids))
                selected_electives = tuple(sorted(
                    set(krs.line_ids.mapped("matakuliah_id").ids)
                    & set(electives.ids)
                ))
                self.assertIn(
                    len(selected_electives), expected_elective_counts[slug]
                )
                selected_elective_combinations.add(selected_electives)
            if electives:
                self.assertGreater(
                    len(selected_elective_combinations),
                    1,
                    f"{slug} students should receive varied elective combinations",
                )
            else:
                self.assertEqual(len(selected_elective_combinations), 1)

    def test_semester6_recovery_has_rps_and_weights(self):
        Rps = self.env["erpobe.akademik.rps"].sudo()
        period = self.env["erpobe.akademik.tahunajaran"].sudo().search([
            ("tahun_ajaran", "=", "2024/2025"),
            ("semester", "=", "genap"),
        ], limit=1)
        offers = self.env["erpobe.akademik.penawaran"].sudo().search([
            ("tahun_ajaran", "=", period.id),
        ])
        semester6_offer_ids = [
            offer.id
            for offer in offers
            if self.env["erpobe.akademik.krs"].sudo().search_count([
                ("penawaran_id", "=", offer.id),
            ])
        ]
        rps_records = Rps.search([
            ("semester", "=", 6),
            ("matakuliah_id.identity_key", "!=", False),
            ("penawaran_line_id.penawaran_id", "in", semester6_offer_ids),
        ], order="penawaran_line_id, version desc, id desc")
        latest_by_offer = {}
        for rps in rps_records:
            latest_by_offer.setdefault(rps.penawaran_line_id.id, rps)
        rps_records = Rps.browse(
            [rps.id for rps in latest_by_offer.values()]
        )
        self.assertTrue(rps_records)
        self.assertEqual(
            len(rps_records),
            len(set(rps_records.mapped("penawaran_line_id").ids)),
        )
        self.assertTrue(all(rps.status == "final" for rps in rps_records))
        validator = self.env["erpobe.weight.validation"]
        for rps in rps_records:
            self.assertTrue(validator.validate_rps(rps)["complete"])
            self.assertEqual(len(rps.kegiatan_perkuliahan_ids), 16)
            self.assertTrue(rps.referensi_ids)
            self.assertTrue(rps.rubrik_penilaian_ids)
            self.assertTrue(
                all(rubric.kriteria_ids for rubric in rps.rubrik_penilaian_ids)
            )
            self.assertTrue(rps.tim_pengampu_ids)
            self.assertIn(rps.koordinator_id, rps.tim_pengampu_ids)
            self.assertTrue(
                all(
                    rps.prodi_id in lecturer.prodi_ids
                    for lecturer in rps.tim_pengampu_ids
                )
            )
            self.assertEqual(
                round(sum(rps.bobot_cpmk_mk_ids.mapped("bobot_cpmk_mk")), 2),
                100.0,
            )

        krs_records = self.env["erpobe.akademik.krs"].sudo().search([
            ("mahasiswa_id.angkatan", "=", 2022),
            ("penawaran_id", "in", semester6_offer_ids),
        ])
        krs_records = krs_records.filtered(
            lambda krs: any(krs.line_ids.mapped("matakuliah_id.identity_key"))
        )
        self.assertTrue(krs_records)
        program_slugs = {
            self.env.ref(f"erpobe.prodi_{slug}").id: slug
            for slug in ("si", "ti", "mf", "el")
        }
        expected_elective_counts = {
            "si": {0},
            "ti": {1, 2},
            "mf": {1, 2},
            "el": {1, 2},
        }
        for krs in krs_records:
            slug = program_slugs[krs.prodi_id.id]
            courses = self.env["erpobe.master.matakuliah"].sudo().search([
                ("prodi_id", "=", krs.prodi_id.id),
                ("semester", "=", 6),
                ("identity_key", "!=", False),
            ])
            mandatory = courses.filtered(
                lambda course: "Pilihan" not in (course.status_mk or "")
            )
            electives = courses.filtered(
                lambda course: "Pilihan" in (course.status_mk or "")
            )
            selected_ids = set(krs.line_ids.mapped("matakuliah_id").ids)
            self.assertLessEqual(krs.total_sks, 24)
            self.assertTrue(set(mandatory.ids) <= selected_ids)
            self.assertTrue(selected_ids <= set(courses.ids))
            selected_electives = selected_ids & set(electives.ids)
            self.assertIn(
                len(selected_electives), expected_elective_counts[slug]
            )
            self.assertTrue(all(line.origin == "simulated" for line in krs.line_ids))

    def test_fixture_loader_creates_2022_cohort(self):
        seeder = self.env["erpobe.fixture.seeder"].sudo()
        self.assertTrue(seeder.load_2022_cohort())
        fixture_students = self.env["erpobe.master.mahasiswa"].sudo().search_count([
            ("nim", "=like", "SIM%"),
        ])
        self.assertGreaterEqual(fixture_students, 240)

    def test_official_curriculum_documents_import_idempotently(self):
        loader = self.env["erpobe.official.curriculum"].sudo()
        first = loader.load_all()
        Krs = self.env["erpobe.akademik.krs"].sudo()
        first_krs = Krs.search([
            ("mahasiswa_id.angkatan", "=", 2022),
            ("tahun_ajaran.tahun_ajaran", "=", "2024/2025"),
            ("tahun_ajaran.semester", "=", "genap"),
        ])
        first_line_ids = set(first_krs.line_ids.ids)
        rps_count = self.env["erpobe.akademik.rps"].sudo().search_count([
            ("semester", "=", 6),
            ("matakuliah_id.identity_key", "!=", False),
        ])
        second = loader.load_all()
        self.assertEqual(
            self.env["erpobe.akademik.rps"].sudo().search_count([
                ("semester", "=", 6),
                ("matakuliah_id.identity_key", "!=", False),
            ]),
            rps_count,
        )
        second_krs = Krs.search([
            ("mahasiswa_id.angkatan", "=", 2022),
            ("tahun_ajaran.tahun_ajaran", "=", "2024/2025"),
            ("tahun_ajaran.semester", "=", "genap"),
        ])
        self.assertEqual(set(second_krs.line_ids.ids), first_line_ids)

        expected = {
            "si": (56, 9),
            "ti": (64, 11),
            "mf": (55, 8),
            "el": (62, 8),
        }
        for slug, (course_count, cpl_count) in expected.items():
            self.assertEqual(first[slug]["courses"], course_count)
            self.assertEqual(first[slug]["cpls"], cpl_count)
            self.assertEqual(second[slug]["courses"], course_count)
            self.assertEqual(second[slug]["cpls"], cpl_count)

        period = self.env["erpobe.akademik.tahunajaran"].sudo().search(
            [("aktif", "=", True)]
        )
        self.assertEqual(len(period), 1)
        self.assertEqual(period.tahun_ajaran, "2025/2026")
        self.assertEqual(period.semester, "genap")

    def test_fixture_krs_and_khs_cover_all_eight_periods_idempotently(self):
        seeder = self.env["erpobe.fixture.seeder"].sudo()
        seeder.load_2022_cohort_if_enabled()
        students = self.env["erpobe.master.mahasiswa"].sudo().search([
            ("nim", "=like", "SIM%"),
        ])
        self.assertEqual(len(students), 240)
        krs_records = self.env["erpobe.akademik.krs"].sudo().search([
            ("mahasiswa_id", "in", students.ids),
        ])
        self.assertEqual(len(krs_records), len(students) * 8)
        periods = {
            (period.tahun_ajaran, period.semester): period.id
            for period in self.env["erpobe.akademik.tahunajaran"].sudo().search([
                ("tahun_ajaran", "in", [
                    "2022/2023", "2023/2024", "2024/2025", "2025/2026",
                ]),
            ])
        }
        expected_periods = [
            ("2022/2023", "ganjil"),
            ("2022/2023", "genap"),
            ("2023/2024", "ganjil"),
            ("2023/2024", "genap"),
            ("2024/2025", "ganjil"),
            ("2024/2025", "genap"),
            ("2025/2026", "ganjil"),
            ("2025/2026", "genap"),
        ]
        self.assertEqual(len(periods), 8)
        for year_term in expected_periods:
            period_id = periods[year_term]
            self.assertEqual(
                len(krs_records.filtered(
                    lambda krs: krs.penawaran_id.tahun_ajaran.id == period_id
                )),
                len(students),
            )
        self.assertEqual(len(krs_records.mapped("penawaran_id.tahun_ajaran")), 8)
        self.assertTrue(all(krs.total_sks <= 24 for krs in krs_records))
        self.assertTrue(all(
            line.matakuliah_id.prodi_id == krs.prodi_id
            and line.matakuliah_id.semester == (
                expected_periods.index((
                    krs.penawaran_id.tahun_ajaran.tahun_ajaran,
                    krs.penawaran_id.tahun_ajaran.semester,
                )) + 1
            )
            and line.origin == "simulated"
            and line.penawaran_line_id.penawaran_id == krs.penawaran_id
            for krs in krs_records
            for line in krs.line_ids
        ))

        reports = self.env["erpobe.report.khs"].sudo().search([
            ("mahasiswa_id", "in", students.ids),
        ])
        self.assertEqual(len(reports), len(students) * 8)
        self.assertFalse(reports.filtered(lambda report: not report.tahun_ajaran_id))
        self.assertEqual(len(reports.mapped("tahun_ajaran_id")), 8)
        self.assertTrue(all(
            line.grade_id.krs_line_id.krs_id.penawaran_id.tahun_ajaran
            == report.tahun_ajaran_id
            and line.grade_id.krs_line_id.mahasiswa_id == report.mahasiswa_id
            and line.grade_id.krs_line_id.matakuliah_id.prodi_id == report.prodi_id
            for report in reports
            for line in report.mk_line_ids
        ))

        first_record_ids = (
            set(krs_records.ids),
            set(krs_records.line_ids.ids),
            set(reports.ids),
        )
        seeder.load_2022_cohort_if_enabled()
        self.env.invalidate_all()
        second_krs = self.env["erpobe.akademik.krs"].sudo().search([
            ("mahasiswa_id", "in", students.ids),
        ])
        second_reports = self.env["erpobe.report.khs"].sudo().search([
            ("mahasiswa_id", "in", students.ids),
        ])
        self.assertEqual(
            (set(second_krs.ids), set(second_krs.line_ids.ids), set(second_reports.ids)),
            first_record_ids,
        )

    def test_load_all_batches_krs_only_changes_for_unique_students(self):
        self.env["erpobe.fixture.seeder"].sudo().load_2022_cohort()
        students = (
            self._create_importer_student("prodi_ti")
            | self._create_importer_student("prodi_ti")
        )
        Grade = self.env["erpobe.grade.komponen"].sudo()
        grade_counts_before = {
            student.id: Grade.search_count([
                ("mahasiswa_id", "=", student.id),
            ])
            for student in students
        }
        loader = self.env["erpobe.official.curriculum"].sudo()
        report_model_class = type(self.env["erpobe.report.khs"])
        original_generate = report_model_class.action_generate_khs
        batches = []

        def capture_batch(report_model, student_ids):
            batches.append(tuple(student_ids))
            return original_generate(report_model, student_ids)

        def skip_grade_changes(
            importer,
            force=False,
            affected_student_ids=None,
            seed=None,
            student_ids=None,
        ):
            return 0

        with (
            patch.object(report_model_class, "action_generate_khs", capture_batch),
            patch.object(
                type(loader), "_generate_dummy_grades", skip_grade_changes
            ),
        ):
            summary = loader.load_all()

        self.assertEqual(len(batches), 1)
        self.assertEqual(len(batches[0]), len(set(batches[0])))
        self.assertTrue(set(students.ids) <= set(batches[0]))
        self.assertGreaterEqual(summary["operations"]["krs_lines"], 2)
        for student in students:
            krs = self.env["erpobe.akademik.krs"].sudo().search([
                ("mahasiswa_id", "=", student.id),
                ("tahun_ajaran.tahun_ajaran", "=", "2024/2025"),
                ("tahun_ajaran.semester", "=", "genap"),
            ], limit=1)
            self.assertTrue(krs)
            self.assertGreater(len(krs.line_ids), 1)
            self.assertEqual(
                Grade.search_count([("mahasiswa_id", "=", student.id)]),
                grade_counts_before[student.id],
            )
            khs = self.env["erpobe.report.khs"].sudo().search([
                ("mahasiswa_id", "=", student.id),
                ("tahun_ajaran_id", "=", krs.penawaran_id.tahun_ajaran.id),
            ])
            self.assertEqual(len(khs), 1)

    def test_fixture_and_importer_use_one_final_khs_batch(self):
        report_model_class = type(self.env["erpobe.report.khs"])
        original_generate = report_model_class.action_generate_khs
        batches = []

        def capture_batch(report_model, student_ids):
            batches.append(tuple(student_ids))
            return original_generate(report_model, student_ids)

        with patch.object(report_model_class, "action_generate_khs", capture_batch):
            self.env["erpobe.fixture.seeder"].sudo().load_2022_cohort_if_enabled()

        self.assertLessEqual(len(batches), 1)
        if batches:
            self.assertEqual(len(batches[0]), len(set(batches[0])))

    def test_load_all_exception_does_not_leak_defer_context(self):
        loader = self.env["erpobe.official.curriculum"].sudo()
        original_context = dict(loader.env.context)
        with (
            patch.object(
                type(loader), "_read_document", side_effect=RuntimeError("test failure")
            ),
            self.assertRaisesRegex(RuntimeError, "test failure"),
        ):
            loader.load_all()

        self.assertEqual(loader.env.context, original_context)
        self.assertNotIn("defer_khs_refresh", loader.env.context)

    def test_load_all_preserves_legacy_krs_and_grade_history(self):
        student = self.env["erpobe.master.mahasiswa"].sudo().search([
            ("prodi_id", "=", self.env.ref("erpobe.prodi_ti").id),
            ("angkatan", "=", 2022),
        ], limit=1)
        krs = self.env["erpobe.akademik.krs"].sudo().search([
            ("mahasiswa_id", "=", student.id),
            ("penawaran_id.tahun_ajaran.tahun_ajaran", "=", "2024/2025"),
            ("penawaran_id.tahun_ajaran.semester", "=", "genap"),
        ], limit=1)
        self.assertTrue(krs)
        suffix = uuid.uuid4().hex[:10]
        legacy_course = self.env["erpobe.master.matakuliah"].sudo().create({
            "name": "Legacy Course Test %s" % suffix,
            "kode_mk": "LEGACY-%s" % suffix.upper(),
            "prodi_id": student.prodi_id.id,
            "sks": 1,
            "semester": 6,
        })
        offer_line = self.env["erpobe.akademik.penawaran.line"].sudo().create({
            "penawaran_id": krs.penawaran_id.id,
            "matakuliah_id": legacy_course.id,
            "rombel_ids": [Command.set([student.rombel_id.id])],
        })
        line = self.env["erpobe.akademik.krs.line"].sudo().create({
            "krs_id": krs.id,
            "penawaran_line_id": offer_line.id,
        })
        component = self.env["erpobe.akademik.komponen"].sudo().search(
            [], limit=1
        )
        grade_model = self.env["erpobe.grade.komponen"].sudo()
        grade = grade_model.with_context(
            defer_academic_recompute=True
        ).create({
            "krs_line_id": line.id,
            "komponen_id": component.id,
            "nilai": 73.0,
            "origin": "simulated",
            "is_graded": True,
        })

        grade_ids = grade_model.search([
            ("krs_line_id", "=", line.id),
        ]).ids
        grade_values = {
            record.id: (record.nilai, record.origin, record.is_graded)
            for record in grade_model.browse(grade_ids)
        }
        audit_model = self.env["erpobe.grade.komponen.audit"].sudo()
        audit_ids = audit_model.search([
            ("grade_id", "in", grade_ids),
        ]).ids

        self.env["erpobe.official.curriculum"].sudo().load_all()

        self.assertTrue(line.exists())
        remaining_grades = grade_model.browse(grade_ids).exists()
        self.assertEqual(set(remaining_grades.ids), set(grade_ids))
        self.assertEqual(
            {
                record.id: (record.nilai, record.origin, record.is_graded)
                for record in remaining_grades
            },
            grade_values,
        )
        self.assertTrue(set(audit_ids) <= set(audit_model.search([
            ("grade_id", "in", grade_ids),
        ]).ids))

    def test_deferred_rps_status_change_does_not_generate_khs_individually(self):
        Rps = self.env["erpobe.akademik.rps"].sudo()
        rps = Rps.search([
            ("status", "=", "final"),
            ("semester", "=", 6),
            ("penawaran_line_id", "!=", False),
        ], limit=1)
        self.assertTrue(rps)
        rombel = rps.penawaran_line_id.penawaran_id.rombel_ids.filtered(
            lambda record: record.prodi_id == rps.matakuliah_id.prodi_id
        )[:1]
        self.assertTrue(rombel)
        suffix = uuid.uuid4().hex[:10]
        student = self.env["erpobe.master.mahasiswa"].sudo().create({
            "partner_id": self.env["res.partner"].sudo().create({
                "name": "KHS RPS Test %s" % suffix,
                "email": "khs-rps-%s@example.test" % suffix,
            }).id,
            "nim": "KHS-RPS-%s" % suffix.upper(),
            "rombel_id": rombel.id,
        })
        krs = self.env["erpobe.akademik.krs"].sudo().with_context(
            defer_khs_refresh=True
        ).create({
            "mahasiswa_id": student.id,
            "penawaran_id": rps.penawaran_line_id.penawaran_id.id,
        })
        krs_line = self.env["erpobe.akademik.krs.line"].sudo().with_context(
            defer_khs_refresh=True
        ).create({
            "krs_id": krs.id,
            "penawaran_line_id": rps.penawaran_line_id.id,
        })
        krs.with_context(
            allow_krs_state_change=True,
            defer_khs_refresh=True,
        ).write({"state": "approved"})
        revision = rps.copy()
        self.assertEqual(revision.status, "review")

        GradeMk = self.env["erpobe.grade.mk"].sudo().with_context(
            defer_khs_refresh=True
        )
        grade = GradeMk.search([
            ("krs_line_id", "=", krs_line.id),
        ], limit=1)
        if grade:
            grade.write({"rps_id": revision.id})
        else:
            GradeMk.create({
                "mahasiswa_id": student.id,
                "mk_id": krs_line.matakuliah_id.id,
                "krs_line_id": krs_line.id,
                "rps_id": revision.id,
            })

        report_model_class = type(self.env["erpobe.report.khs"])
        generated_batches = []

        def capture_batch(report_model, student_ids):
            generated_batches.append(tuple(student_ids))

        with patch.object(
            report_model_class, "action_generate_khs", capture_batch
        ):
            revision.with_context(defer_khs_refresh=True).write(
                {"status": "draft"}
            )

        self.assertEqual(revision.status, "draft")
        self.assertEqual(generated_batches, [])

    def test_repeated_khs_generation_preserves_detail_ids_and_report_count(self):
        report_model = self.env["erpobe.report.khs"].sudo()
        report = report_model.search([("mk_line_ids", "!=", False)], limit=1)
        self.assertTrue(report)

        detail_fields = (
            "mk_line_ids",
            "cpmk_line_ids",
            "cpl_line_ids",
            "komponen_line_ids",
        )
        report_model.action_generate_khs([report.mahasiswa_id.id])
        report_domain = [("mahasiswa_id", "=", report.mahasiswa_id.id)]
        first_report_count = report_model.search_count(report_domain)
        first_ids = {
            field_name: set(report[field_name].ids) for field_name in detail_fields
        }
        report_model.action_generate_khs([report.mahasiswa_id.id])
        report.invalidate_recordset(detail_fields)

        self.assertEqual(
            {
                field_name: set(report[field_name].ids)
                for field_name in detail_fields
            },
            first_ids,
        )
        self.assertEqual(
            report_model.search_count(report_domain),
            first_report_count,
        )

    def test_official_curriculum_records_have_provenance(self):
        Source = self.env["erpobe.akademik.fixture.source"].sudo()
        for model_name in (
            "erpobe.akademik.kurikulum",
            "erpobe.akademik.cpl",
            "erpobe.akademik.cpmk",
            "erpobe.akademik.cpl.mk.cpmk",
            "erpobe.akademik.mk.cpl",
        ):
            sources = Source.search([
                ("record_model", "=", model_name),
                ("source_type", "=", "official"),
            ])
            self.assertTrue(sources, model_name)

        course_sources = Source.search([
            ("record_model", "=", "erpobe.master.matakuliah"),
            ("fixture_key", "=like", "official_curriculum_erpobe_master_matakuliah_%"),
        ])
        self.assertTrue(course_sources)
        self.assertTrue(
            all(source.source_type in ("official", "mixed") for source in course_sources)
        )
        self.assertTrue(
            any(source.source_type == "mixed" for source in course_sources)
        )

    def test_placeholder_course_codes_remain_distinct(self):
        loader = self.env["erpobe.official.curriculum"].sudo()
        text = loader._read_document("ti")
        courses = loader.parse_courses(text)
        placeholders = [
            course for course in courses
            if course["code"].endswith("602XX")
        ]
        names = {course["name"] for course in placeholders}
        self.assertGreaterEqual(len(placeholders), 4)
        self.assertEqual(len(names), len(placeholders))
