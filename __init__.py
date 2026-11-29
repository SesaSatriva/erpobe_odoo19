from . import controllers
from . import models
from . import wizard


def post_init_hook(env):
    env["erpobe.fixture.seeder"].sudo().load_2022_cohort_if_enabled()