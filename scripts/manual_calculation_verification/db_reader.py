import psycopg2
from psycopg2.extras import RealDictCursor


TARGET_DATABASE = "erpobe_final"


class ReadOnlyDatabase:
    def __init__(self, database=TARGET_DATABASE, host=None, port=None, user=None):
        if database != TARGET_DATABASE:
            raise ValueError(
                "Refusing to connect to a database other than erpobe_final"
            )
        params = {
            "dbname": database,
            "options": "-c default_transaction_read_only=on",
        }
        if host:
            params["host"] = host
        if port:
            params["port"] = port
        if user:
            params["user"] = user
        self.connection = psycopg2.connect(**params)
        self.connection.set_session(readonly=True, autocommit=False)

    def fetch(self, query, params=None):
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchall()

    def close(self):
        self.connection.close()


class DataReader:
    def __init__(self, database):
        self.database = database

    def inventory(self):
        return self.database.fetch(
            """
            SELECT p.id, p.name,
                   count(DISTINCT m.id) AS students,
                   count(DISTINCT gc.id) AS grade_cpmk,
                   count(DISTINCT gm.id) AS grade_mk,
                   count(DISTINCT gcpl.id) AS grade_cpl
            FROM erpobe_master_prodi p
            LEFT JOIN erpobe_master_mahasiswa m ON m.prodi_id = p.id
            LEFT JOIN erpobe_grade_cpmk gc ON gc.mahasiswa_id = m.id
            LEFT JOIN erpobe_grade_mk gm ON gm.mahasiswa_id = m.id
            LEFT JOIN erpobe_grade_cpl gcpl ON gcpl.mahasiswa_id = m.id
            GROUP BY p.id, p.name
            ORDER BY p.name
            """
        )

    def identities(self):
        return self.database.fetch(
            """
            SELECT m.id AS mahasiswa_id, m.nim, m.prodi_id, p.name AS prodi_name
            FROM erpobe_master_mahasiswa m
            JOIN erpobe_master_prodi p ON p.id = m.prodi_id
            ORDER BY p.name, m.nim
            """
        )

    def cpmk_grade_rows(self):
        return self.database.fetch(
            """
            SELECT gc.id, gc.mahasiswa_id, gc.cpmk_id, gc.krs_line_id, gc.rps_id,
                   gc.nilai_cpmk, gc.is_available, gc.mk_id,
                   m.nim, p.id AS prodi_id, p.name AS prodi_name,
                   c.kode_cpmk, c.mk_id AS cpmk_mk_id,
                   mk.kode_mk, mk.name AS mk_name,
                   r.status AS rps_status, krs.state AS krs_state
            FROM erpobe_grade_cpmk gc
            JOIN erpobe_master_mahasiswa m ON m.id = gc.mahasiswa_id
            JOIN erpobe_master_prodi p ON p.id = m.prodi_id
            JOIN erpobe_akademik_cpmk c ON c.id = gc.cpmk_id
            LEFT JOIN erpobe_master_matakuliah mk ON mk.id = gc.mk_id
            LEFT JOIN erpobe_akademik_rps r ON r.id = gc.rps_id
            LEFT JOIN erpobe_akademik_krs_line kl ON kl.id = gc.krs_line_id
            LEFT JOIN erpobe_akademik_krs krs ON krs.id = kl.krs_id
            ORDER BY p.name, m.nim, mk.kode_mk, c.kode_cpmk
            """
        )

    def cpmk_allocations(self):
        return self.database.fetch(
            """
            SELECT a.id, a.rps_id, a.cpmk_id,
                   COALESCE(a.rps_komponen_id,
                     (SELECT s.id
                      FROM erpobe_akademik_rps_komponen s
                      WHERE s.rps_id = a.rps_id
                        AND s.komponen_id = a.komponen_penilaian
                        AND s.aktif
                      ORDER BY s.id LIMIT 1)) AS rps_komponen_id,
                   a.bobot_komponen_cpmk,
                   s.bobot AS snapshot_bobot,
                   s.aktif AS snapshot_aktif,
                   s.name AS component_name
            FROM erpobe_bobot_komponen_cpmk a
            LEFT JOIN erpobe_akademik_rps_komponen s
              ON s.id = COALESCE(a.rps_komponen_id,
                    (SELECT f.id FROM erpobe_akademik_rps_komponen f
                     WHERE f.rps_id=a.rps_id
                       AND f.komponen_id=a.komponen_penilaian
                       AND f.aktif ORDER BY f.id LIMIT 1))
            """
        )

    def component_grades(self):
        return self.database.fetch(
            """
            SELECT gk.id, gk.krs_line_id, gk.rps_id, gk.rps_komponen_id,
                   gk.mahasiswa_id, gk.nilai, gk.is_graded
            FROM erpobe_grade_komponen gk
            """
        )

    def mk_grade_rows(self):
        return self.database.fetch(
            """
            SELECT gm.id, gm.mahasiswa_id, gm.mk_id, gm.krs_line_id, gm.rps_id,
                   gm.nilai_mk, gm.is_available,
                   m.nim, p.id AS prodi_id, p.name AS prodi_name,
                   mk.kode_mk, mk.name AS mk_name,
                   r.status AS rps_status, krs.state AS krs_state
            FROM erpobe_grade_mk gm
            JOIN erpobe_master_mahasiswa m ON m.id = gm.mahasiswa_id
            JOIN erpobe_master_prodi p ON p.id = m.prodi_id
            JOIN erpobe_master_matakuliah mk ON mk.id = gm.mk_id
            LEFT JOIN erpobe_akademik_krs_line kl ON kl.id = gm.krs_line_id
            LEFT JOIN erpobe_akademik_krs krs ON krs.id = kl.krs_id
            LEFT JOIN erpobe_akademik_rps r ON r.id = gm.rps_id
            ORDER BY p.name, m.nim, mk.kode_mk
            """
        )

    def mk_weights(self):
        return self.database.fetch(
            """
            SELECT rps_id, cpmk_id, bobot_cpmk_mk
            FROM erpobe_bobot_cpmk_mk
            """
        )

    def cpl_grade_rows(self):
        return self.database.fetch(
            """
            SELECT gc.id, gc.mahasiswa_id, gc.cpl_id, gc.nilai_cpl,
                   gc.is_available, m.nim, p.id AS prodi_id, p.name AS prodi_name,
                   c.kode_cpl, c.name AS cpl_name
            FROM erpobe_grade_cpl gc
            JOIN erpobe_master_mahasiswa m ON m.id = gc.mahasiswa_id
            JOIN erpobe_master_prodi p ON p.id = m.prodi_id
            JOIN erpobe_akademik_cpl c ON c.id = gc.cpl_id
            ORDER BY p.name, m.nim, c.kode_cpl
            """
        )

    def cpl_mappings(self):
        return self.database.fetch(
            """
            SELECT cpl_id, cpmk_id, mk_id, bobot_cpl_cpmk
            FROM erpobe_akademik_cpl_mk_cpmk
            """
        )

    def course_cpl_mappings(self):
        return self.database.fetch(
            """
            SELECT cpl_id, mk_id
            FROM erpobe_akademik_mk_cpl
            """
        )
