from odoo.addons.erpobe.models.cpl_classification import (
    CPL_CLASSIFICATIONS_BY_PROGRAM,
    CPL_PRODI_CODES,
)


def migrate(cr, version):
    pending_updates = []
    for program_slug, classifications in CPL_CLASSIFICATIONS_BY_PROGRAM.items():
        program_code = CPL_PRODI_CODES[program_slug]
        for cpl_code, expected_type in classifications.items():
            cr.execute(
                """
                SELECT c.id, c.jenis_cpl
                  FROM erpobe_akademik_cpl c
                  JOIN erpobe_master_prodi p ON p.id = c.prodi_id
                 WHERE p.kode = %s AND c.kode_cpl = %s
                """,
                (program_code, cpl_code),
            )
            records = cr.fetchall()
            if len(records) != 1:
                raise RuntimeError(
                    "Klasifikasi CPL ditahan: %s/%s ditemukan %s record, "
                    "seharusnya tepat satu."
                    % (program_code, cpl_code, len(records))
                )
            record_id, current_type = records[0]
            if current_type not in {None, "lainnya", expected_type}:
                raise RuntimeError(
                    "Klasifikasi CPL %s/%s sudah bernilai %s, berbeda dari "
                    "hasil validasi %s; tidak ditimpa."
                    % (program_code, cpl_code, current_type, expected_type)
                )
            if current_type != expected_type:
                pending_updates.append((record_id, expected_type))

    for record_id, expected_type in pending_updates:
        cr.execute(
            "UPDATE erpobe_akademik_cpl SET jenis_cpl = %s WHERE id = %s",
            (expected_type, record_id),
        )
        if cr.rowcount != 1:
            raise RuntimeError(
                "Pembaruan klasifikasi CPL %s gagal; transaksi upgrade harus dibatalkan."
                % record_id
            )
