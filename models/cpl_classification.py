from odoo.exceptions import ValidationError


CPL_PRODI_CODES = {
    "si": "SI",
    "ti": "IN",
    "mf": "MF",
    "el": "EL",
}

CPL_CLASSIFICATIONS_BY_PROGRAM = {
    "si": {
        "CPL-1": "sikap",
        "CPL-2": "pengetahuan",
        "CPL-3": "keterampilan_khusus",
        "CPL-4": "keterampilan_khusus",
        "CPL-5": "keterampilan_umum",
        "CPL-6": "keterampilan_khusus",
        "CPL-7": "keterampilan_umum",
        "CPL-8": "keterampilan_khusus",
        "CPL-9": "keterampilan_umum",
    },
    "ti": {
        "CPL-1": "pengetahuan",
        "CPL-2": "keterampilan_khusus",
        "CPL-3": "keterampilan_khusus",
        "CPL-4": "keterampilan_khusus",
        "CPL-5": "keterampilan_khusus",
        "CPL-6": "keterampilan_umum",
        "CPL-7": "keterampilan_umum",
        "CPL-8": "keterampilan_umum",
        "CPL-9": "sikap",
        "CPL-10": "keterampilan_umum",
        "CPL-11": "keterampilan_khusus",
    },
    "mf": {
        "CPL-1": "sikap",
        "CPL-2": "pengetahuan",
        "CPL-3": "keterampilan_khusus",
        "CPL-4": "keterampilan_khusus",
        "CPL-5": "keterampilan_khusus",
        "CPL-6": "keterampilan_khusus",
        "CPL-7": "keterampilan_umum",
        "CPL-8": "lainnya",
    },
    "el": {
        "CPL-1": "sikap",
        "CPL-2": "pengetahuan",
        "CPL-3": "keterampilan_umum",
        "CPL-4": "keterampilan_khusus",
        "CPL-5": "keterampilan_khusus",
        "CPL-6": "keterampilan_umum",
        "CPL-7": "keterampilan_khusus",
        "CPL-8": "keterampilan_khusus",
    },
}

CPL_CLASSIFICATION_REVIEW = {
    ("mf", "CPL-8"): (
        "CPL menggabungkan eksperimen, analisis data, teknologi informasi, "
        "adaptasi inovasi manufaktur, pembelajaran sepanjang hayat, dan "
        "kewirausahaan tanpa satu kompetensi utama yang cukup dominan."
    ),
}


def classify_cpl(program_slug, code):
    try:
        return CPL_CLASSIFICATIONS_BY_PROGRAM[program_slug][code]
    except KeyError as error:
        raise ValidationError(
            "Klasifikasi CPL belum divalidasi untuk %s / %s."
            % (program_slug, code)
        ) from error
