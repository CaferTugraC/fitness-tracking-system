"""Start the Fitness Tracking System web UI.

    python src/run.py           -> http://127.0.0.1:5000
    python src/run.py --check   -> only verify the database connection and exit
"""
import os
import sys

import pyodbc

from fitness_ui import create_app
from fitness_ui.db import DataError, connect, find_access_driver, python_bits

app = create_app()


def check():
    path = app.config["DB_PATH"]
    print(f"Python      : {python_bits()}-bit {sys.version.split()[0]}")
    print(f"ODBC sürücü : {find_access_driver() or '(bulunamadı)'}")
    print(f"Veritabanı  : {path}")
    try:
        conn = connect(path)
    except DataError as exc:
        print(f"\n[HATA]\n{exc}")
        return False
    try:
        users = conn.cursor().execute("SELECT COUNT(*) FROM users").fetchone()[0]
    except pyodbc.Error as exc:
        print(f"\n[HATA] Bağlanıldı ama tablolar okunamadı; build_db.ps1 -Mode Rebuild çalıştırın.\n{exc}")
        return False
    finally:
        conn.close()
    print(f"\n[OK] Bağlantı başarılı ({users} kullanıcı).")
    return True


if __name__ == "__main__":
    ok = check()
    if "--check" in sys.argv:
        # The ACE ODBC driver can crash while being unloaded at interpreter shutdown
        # (exit code 0xC0000005); skip the unload so the exit code stays meaningful.
        sys.stdout.flush()
        os._exit(0 if ok else 1)
    if not ok:
        print("\nUygulama yine de başlatılıyor; sorun giderilene kadar sayfalar bu hatayı gösterecek.\n")
    app.run(
        host=os.environ.get("FTS_HOST", "127.0.0.1"),
        port=int(os.environ.get("FTS_PORT", "5000")),
        debug=os.environ.get("FTS_DEBUG") == "1",
    )
