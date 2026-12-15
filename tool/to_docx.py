"""Convert MinerU ZIP results into Word (.docx) files, fully offline.

Usage (inside the activated .venv):
    python to_docx.py <folder with MinerU .zip results> [output folder] [--force]

For every <name>.zip produced by `mineru-kit parse ... -f zip`, writes <name>.docx
using MinerU's own built-in Word renderer. No network access is used.
Already-converted contracts are skipped unless --force is given.
Table cells where OCR glued field labels together ("NgEmail:") get line breaks restored.
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
import zipfile
from pathlib import Path

from docvortex.assets import validate_image_sidecar_path
from mineru.parser.base import ParseResult
from mineru.render import DocxRenderOptions, RenderFormat, render


def _resolver(root: Path):
    root = root.resolve()

    def resolve(relative_path: str) -> bytes:
        safe = validate_image_sidecar_path(relative_path)
        candidate = (root / safe).resolve()
        if root not in candidate.parents:
            raise ValueError(f"Unsafe asset path: {relative_path}")
        return candidate.read_bytes()

    return resolve


# Field labels that typically start a new line in contract tables (notice / contact
# details, signature blocks). A line break is inserted before a label ONLY when OCR
# glued it directly onto the previous word with no space (e.g. "NgEmail:" or
# ".comAddress:"). Words are never changed; only line breaks are added.
_LABELS = (
    "Name", "Email", "E-mail", "Address", "Attention", "Attn", "Tel", "Telephone",
    "Phone", "Mobile", "Fax", "Title", "Designation", "Position", "Date", "Signature",
    "Signed", "Witness", "Company", "Contact", "Registration",
)
_GLUED_LABEL = re.compile(r"(?<=[^\s>])(?=(?:" + "|".join(map(re.escape, _LABELS)) + r")\s*:)")


def _restore_cell_line_breaks(middle_dict: dict) -> int:
    """Insert <br> before glued field labels inside table cell HTML. Returns count."""
    count = 0

    def fix_html(html: str) -> str:
        nonlocal count
        parts = re.split(r"(<[^>]+>)", html)  # never touch text inside HTML tags
        for i, part in enumerate(parts):
            if part and not part.startswith("<"):
                parts[i], n = _GLUED_LABEL.subn("<br>", part)
                count += n
        return "".join(parts)

    def walk(node):
        if isinstance(node, dict):
            if node.get("type") == "table_body" and isinstance(node.get("content"), str):
                node["content"] = fix_html(node["content"])
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(middle_dict)
    return count


def convert(zip_path: Path, out_dir: Path) -> Path:
    target = out_dir / f"{zip_path.stem}.docx"
    # Extract next to the output (not the system temp folder) and clean up afterwards.
    with tempfile.TemporaryDirectory(prefix=".docx-", dir=out_dir) as tmp:
        tmp_root = Path(tmp)
        with zipfile.ZipFile(zip_path) as zf:
            for member in zf.namelist():
                dest = (tmp_root / member).resolve()
                if tmp_root.resolve() not in dest.parents:
                    raise ValueError(f"Unsafe path in {zip_path.name}: {member}")
            zf.extractall(tmp_root)
        middle = tmp_root / "middle_json.json"
        if not middle.is_file():
            raise FileNotFoundError(f"{zip_path.name} has no middle_json.json")
        middle_dict = json.loads(middle.read_text(encoding="utf-8"))
        fixed = _restore_cell_line_breaks(middle_dict)
        if fixed:
            print(f"      {zip_path.name}: restored {fixed} line break(s) in table cells")
        result = ParseResult.from_json(json.dumps(middle_dict))
        data = render(
            result.middle_json,
            RenderFormat.DOCX,
            options=DocxRenderOptions(asset_resolver=_resolver(tmp_root)),
        )
        target.write_bytes(data)
    return target


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--force"]
    force = "--force" in sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    src = Path(args[0])
    out_dir = Path(args[1]) if len(args) > 1 else src
    out_dir.mkdir(parents=True, exist_ok=True)
    zips = sorted(src.glob("*.zip"))
    if not zips:
        print(f"No .zip results found in {src}")
        return 1
    failures = 0
    skipped = 0
    for z in zips:
        target = out_dir / f"{z.stem}.docx"
        # Skip contracts already converted from this exact result, so Word files you
        # have edited are not overwritten. Use --force to regenerate everything.
        if not force and target.exists() and target.stat().st_mtime >= z.stat().st_mtime:
            skipped += 1
            print(f"SKIP  {target.name} (already up to date)")
            continue
        try:
            print(f"OK    {convert(z, out_dir)}")
        except Exception as exc:  # report and continue with the next file
            failures += 1
            print(f"FAIL  {z.name}: {exc}")
    print(f"Done: {len(zips) - failures - skipped} converted, {skipped} skipped, {failures} failed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
