"""Start-up setup for hosts where you can't run commands (Vercel).

With AUTO_SETUP=true, each fresh start of the API:
  1. applies any pending database migrations,
  2. loads the gym's plans if the database has none (never overwrites your price changes),
  3. creates the first owner login from OWNER_EMAIL / OWNER_PASSWORD while there are no staff logins.
Every step is a no-op once done, so it is safe on every cold start.
"""

import logging
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import func, select, text

from app.config import settings

logger = logging.getLogger("aathlytx.setup")
BACKEND = Path(__file__).resolve().parent.parent


@contextmanager
def _setup_lock():
    """Only one starting instance migrates at a time (MySQL/TiDB named lock)."""
    from app.db import engine

    if engine.dialect.name != "mysql":
        yield
        return
    with engine.connect() as conn:
        conn.execute(text("SELECT GET_LOCK('aathlytx:setup', 60)"))
        try:
            yield
        finally:
            conn.execute(text("SELECT RELEASE_LOCK('aathlytx:setup')"))


def migrate() -> None:
    from alembic import command
    from alembic.config import Config

    cfg = Config(str(BACKEND / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND / "alembic"))
    command.upgrade(cfg, "head")


def run() -> None:
    from app.db import SessionLocal
    from app.models import Plan, StaffUser
    from app.models.enums import Role
    from app.plans import sync_plans
    from app.security import hash_password

    with _setup_lock():
        migrate()
        with SessionLocal.begin() as db:
            if not db.scalar(select(func.count()).select_from(Plan)):
                logger.info("setup: loaded plans %s", sync_plans(db))
            if settings.owner_email and settings.owner_password and not db.scalar(select(func.count()).select_from(StaffUser)):
                if len(settings.owner_password) < 8:
                    logger.error("setup: OWNER_PASSWORD must be at least 8 characters; no owner created")
                else:
                    db.add(StaffUser(name=settings.owner_name, email=settings.owner_email.lower(), password_hash=hash_password(settings.owner_password), role=Role.owner))
                    logger.info("setup: created owner %s", settings.owner_email)


def run_if_enabled() -> None:
    if settings.auto_setup:
        run()
