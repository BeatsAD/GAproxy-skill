#!/usr/bin/env python3
"""Keep the original probe command working for existing installations."""

from pathlib import Path
import runpy


if __name__ == "__main__":
    skill_dir = Path(__file__).resolve().parents[1] / "skills" / "google-desktop-oauth-triage"
    runpy.run_path(str(skill_dir / "scripts" / "probe_google_token.py"), run_name="__main__")
