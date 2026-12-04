"""Persistent local workflow using the provided report examples."""
import os
from pathlib import Path
from .app import create_app as create_base_app


def create_app():
    folder = Path(os.environ.get('VALIDATION_DATA_DIR') or Path(__file__).resolve().parent.parent / '.report-data')
    app = create_base_app(folder, connected=True, report_examples=True)
    if not app.state.data['store']._query("SELECT name FROM sqlite_master WHERE type='table' AND name='REPORT_CONTEXT'"):
        raise RuntimeError('This is an older fixture dataset. Stop the server and run prototype/reset_mockup.py first.')
    return app
