"""Vercel entry point: Vercel serves the ASGI `app` found here."""

from app.setup import run_if_enabled

run_if_enabled()  # migrations, plans and first owner (AUTO_SETUP=true), once per cold start

from app.main import app  # noqa: E402

__all__ = ["app"]
