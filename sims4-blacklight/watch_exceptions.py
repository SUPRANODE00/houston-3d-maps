"""Watch Sims 4 exception reports and summarize new or updated files."""

import glob
import os
import re
import time
import xml.etree.ElementTree as ET


SIMS4_DIR = os.path.join(
    os.path.expanduser("~"),
    "Documents",
    "Electronic Arts",
    "The Sims 4",
)


def parse_exception_file(filepath):
    print("\n[!] Exception report: {}".format(os.path.basename(filepath)))
    try:
        tree = ET.parse(filepath)
        root = tree.getroot()
        reports = root.findall(".//report")
        if not reports:
            print("    No report entries found.")
        for report in reports:
            category = report.findtext("categoryid") or "Unknown"
            desync = report.findtext("desyncdata") or ""
            lines = [line.strip() for line in desync.splitlines() if line.strip()]
            print("    Category : {}".format(category))
            print(
                "    Error    : {}".format(
                    lines[-1] if lines else "No traceback details"
                )
            )
            for line in lines[-12:]:
                if "BlacklightPoster" in line or "main.py" in line or "File " in line:
                    print("      > {}".format(line))
    except (ET.ParseError, OSError, UnicodeError):
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as report:
                text = report.read()
        except OSError as exc:
            print("    Could not read report: {}".format(exc))
            return
        matches = re.findall(r"(Traceback.*?)(?=\n\n|\Z)", text, re.S)
        print(matches[-1][:1200] if matches else text[:1200])


def watch():
    if not os.path.isdir(SIMS4_DIR):
        raise FileNotFoundError("Sims 4 directory not found: {}".format(SIMS4_DIR))

    seen = {}
    print("Watching {} for exception reports (Ctrl+C to stop)...".format(SIMS4_DIR))
    while True:
        paths = glob.glob(os.path.join(SIMS4_DIR, "last*Exception*.txt"))
        for path in sorted(paths, key=os.path.getmtime):
            try:
                signature = (os.path.getmtime(path), os.path.getsize(path))
            except OSError:
                continue
            if seen.get(path) == signature:
                continue
            time.sleep(0.5)
            parse_exception_file(path)
            seen[path] = signature
        time.sleep(2)


if __name__ == "__main__":
    try:
        watch()
    except KeyboardInterrupt:
        print("\nStopped exception watcher.")
