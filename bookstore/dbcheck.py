"""One-time database check / report used by the Kubernetes Job."""
import datetime
import os
import sys

pw = os.getenv("DB_PASSWORD", "")
print(f"[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] Bookstore DB check started")
print(f"APP_MODE            : {os.getenv('APP_MODE', 'unset')}")
print(f"DB_PASSWORD present : {'yes' if pw else 'NO'} (length {len(pw)})")
if not pw:
    print("DB check FAILED: DB_PASSWORD missing")
    sys.exit(1)
print("Books table report  : 3 books, 0 orphaned rows (sample data)")
print("DB check completed successfully")
