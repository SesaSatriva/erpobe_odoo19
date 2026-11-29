from psycopg2 import sql


def migrate(cr, version):
    cr.execute(
        """
        SELECT conname
          FROM pg_constraint
         WHERE conrelid = to_regclass('erpobe_report_khs')
           AND contype = 'u'
           AND pg_get_constraintdef(oid) = 'UNIQUE (mahasiswa_id)'
        """
    )
    for (constraint_name,) in cr.fetchall():
        cr.execute(
            sql.SQL("ALTER TABLE {} DROP CONSTRAINT {}").format(
                sql.Identifier("erpobe_report_khs"),
                sql.Identifier(constraint_name),
            )
        )
