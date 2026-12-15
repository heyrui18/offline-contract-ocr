"""Show the raw table text MinerU produced, to diagnose formatting issues. Offline only.

Usage:  python show_table.py "<path to result .zip>" [keyword]
Prints every table whose text contains the keyword (default: "Contact"),
with hidden characters made visible.
"""

import json
import sys
import zipfile

zip_path = sys.argv[1]
keyword = sys.argv[2] if len(sys.argv) > 2 else "Contact"
middle = json.loads(zipfile.ZipFile(zip_path).read("middle_json.json"))

found = 0


def walk(node):
    global found
    if isinstance(node, dict):
        if node.get("type") == "table_body" and keyword.lower() in str(node.get("content", "")).lower():
            found += 1
            print(f"--- table {found} ---")
            print(repr(node["content"]))
        for value in node.values():
            walk(value)
    elif isinstance(node, list):
        for item in node:
            walk(item)


walk(middle)
if not found:
    print(f'No table containing "{keyword}" found.')
