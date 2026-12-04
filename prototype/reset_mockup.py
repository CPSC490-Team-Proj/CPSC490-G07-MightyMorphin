"""Stop the server first, then run python3 prototype/reset_mockup.py.

Archives the app-owned report demo database and uploads without deleting them.
Restarting run_mockup.py reloads the supplied report examples.
"""
from datetime import datetime
import os
from pathlib import Path

if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    folder = Path(os.environ.get('VALIDATION_DATA_DIR') or root / '.report-data').resolve()
    if not folder.exists():
        print('No report demo data to reset. Start the mockup to load the report examples.')
    elif not (folder / '.connected-workflow').is_file() or not (folder / '.page3-prototype-data').is_file():
        raise SystemExit('Refused: this folder is not marked as connected prototype data.')
    else:
        archive = folder.with_name(folder.name+'.backup-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
        folder.rename(archive)
        print(f'Archived old demo data to {archive}. Restart the mockup for a fresh report queue.')
