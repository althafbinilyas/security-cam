import sqlite3

import config


def view_logs():
    """Print the total detection count and all rows from detections.db newest first."""
    if not config.DB_PATH.exists():
        print(f"Database not found at {config.DB_PATH}")
        print("Total detections: 0")
        return

    with sqlite3.connect(config.DB_PATH) as conn:
        try:
            rows = conn.execute(
                "SELECT id, timestamp, label, snapshot_path FROM detections ORDER BY id DESC"
            ).fetchall()
        except sqlite3.OperationalError:
            print("Total detections: 0")
            return

    print(f"Total detections: {len(rows)}")
    if not rows:
        return

    headers = ("ID", "Timestamp", "Label", "Snapshot Path")
    str_rows = [
        (str(row[0]), str(row[1]), str(row[2]), str(row[3] or ""))
        for row in rows
    ]
    widths = [
        max(len(headers[i]), *(len(r[i]) for r in str_rows))
        for i in range(len(headers))
    ]

    fmt = "  ".join(f"{{:<{w}}}" for w in widths)
    print()
    print(fmt.format(*headers))
    print(fmt.format(*("-" * w for w in widths)))
    for row in str_rows:
        print(fmt.format(*row))


if __name__ == "__main__":
    view_logs()
