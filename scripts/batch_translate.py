"""Hromadny preklad katalogu: stazeni zdroju, vyber textu, davky, kontrola vystupu.

  fetch   PRACOVNI_SLOZKA
  extract PRACOVNI_SLOZKA            -> strings.json a batches/NNN.json
  check   PRACOVNI_SLOZKA            -> translations/<appid>.json z out/*.json
"""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apply_translation import FORMAT, LITERAL, source_files  # noqa: E402
import donny_apps  # noqa: E402

ROOT = donny_apps.ROOT
BATCH_CHARS = 45000
# Literal pouzity na takovem radku je klic, cesta nebo log; neprekladat nikde.
TECHNICAL = re.compile(
    r"flipper_format_|storage_|str(n)?(case)?cmp|strstr|strtok|sscanf|FURI_LOG|furi_record|"
    r"_PATH\b|_PATH\(|furi_string_cmp|furi_thread_alloc|furi_hal_|#\s*define\s+TAG\b|"
    r"(?i:\w*(debug|dbg|_log|log_)\w*\s*\()|furi_assert|furi_check")

DRAWN = re.compile(r"canvas_draw|widget_add|submenu_add|popup_set|dialog_message|elements_|_set_header")


def catalog() -> list[dict]:
    return json.loads(donny_apps.OUTPUT.read_text())["applications"]


def app_dir(work: Path, app: dict) -> Path:
    return work / "src" / app["id"]


def fetch(work: Path) -> None:
    def one(app):
        target = app_dir(work, app)
        if (target / ".done").exists():
            return None
        try:
            donny_apps.checkout(app["repository"], app["revision"], [app["subdir"]], target)
            (target / ".done").touch()
        except Exception as error:  # noqa: BLE001
            return app["id"], str(error)[:200]
        return None
    with ThreadPoolExecutor(8) as pool:
        failed = [r for r in pool.map(one, catalog()) if r]
    (work / "fetch-failed.json").write_text(json.dumps(failed, indent=1))
    print("stazeno", len(catalog()) - len(failed), "selhalo", len(failed))


def technical_texts(folder: Path, files: list[str] | None = None) -> set[str]:
    """Literaly na technickych radcich (klic, cesta, log); prelozit se nesmi."""
    found = set()
    for path in source_files(folder, files):
        code = path.read_text(errors="replace")
        for match in LITERAL.finditer(code):
            start = code.rfind("\n", 0, match.start()) + 1
            end = code.find("\n", match.end())
            if match.group(1) is not None and TECHNICAL.search(
                    code[start:end if end >= 0 else len(code)]):
                found.add(match.group(1))
    return found


def candidates(folder: Path) -> dict[str, str]:
    """Literaly, ktere mohou byt textem na displeji -> radek, kde jsou."""
    found, technical = {}, set()
    for path in sorted(folder.rglob("*.c")):
        if path.is_symlink():
            continue
        code = path.read_text(errors="replace")
        for match in LITERAL.finditer(code):
            text = match.group(1)
            if text is None:
                continue
            start = code.rfind("\n", 0, match.start()) + 1
            end = code.find("\n", match.end())
            line = code[start:end if end >= 0 else len(code)].strip()
            drawn = DRAWN.search(line)
            if TECHNICAL.search(line):
                technical.add(text)
                continue
            plain = FORMAT.sub("", text.replace("\\n", " "))
            if ("\\" in plain or not re.search("[A-Za-z]{2}", plain) or len(text) > 200
                    or re.match(r"^[/.]|^https?:|^[A-Z0-9_]+_[A-Z0-9_]+$", text)
                    or (not drawn and re.match(r"^[a-z0-9_]+$", text))
                    or re.search(r"\.(txt|csv|sub|ir|nfc|bin|conf|log|json)\b", text)):
                continue
            found.setdefault(text, line[:110])
    return {k: v for k, v in found.items() if k not in technical}


def extract(work: Path) -> None:
    done = {p.stem for p in (ROOT / "translations").glob("*.json")}
    for previous in (work / "done").glob("**/*.json"):
        done |= set(json.loads(previous.read_text()))
    strings = {}
    for app in catalog():
        folder = app_dir(work, app)
        if app["id"] in done or not (folder / ".done").exists():
            continue
        found = candidates(folder / app["subdir"])
        if found:
            strings[app["id"]] = found
    (work / "strings.json").write_text(json.dumps(strings, indent=1))
    batches, size = [{}], 0
    for appid in sorted(strings, key=lambda i: len(json.dumps(strings[i]))):
        length = len(json.dumps(strings[appid]))
        if size + length > BATCH_CHARS and batches[-1]:
            batches.append({})
            size = 0
        batches[-1][appid] = strings[appid]
        size += length
    (work / "batches").mkdir(exist_ok=True)
    (work / "out").mkdir(exist_ok=True)
    for n, batch in enumerate(batches):
        (work / "batches" / f"{n:03}.json").write_text(json.dumps(batch, indent=1))
    print("aplikaci", len(strings), "textu", sum(map(len, strings.values())),
          "znaku", sum(len(json.dumps(v)) for v in strings.values()), "davek", len(batches))


def acceptable(old: str, new, glyphs: dict) -> bool:
    if not isinstance(new, str) or new == old:
        return False
    plain = new.replace("\\n", "")
    if not (new.isascii() and new.isprintable()) or '"' in plain or "\\" in plain:
        return False
    if FORMAT.findall(old) != FORMAT.findall(new) or old.count("\\n") != new.count("\\n"):
        return False

    def width(text):
        return max(sum(glyphs.get(c, {"advance": 5})["advance"] for c in part)
                   for part in text.split("\\n"))
    before = width(old)
    return width(new) <= max(before, min(int(before * 1.3) + 12, 124))


def check(work: Path, metrics: Path) -> None:
    glyphs = json.loads(metrics.read_text())["fonts"]["FontSecondary"]
    strings = json.loads((work / "strings.json").read_text())
    apps = {a["id"]: a for a in catalog()}
    written = dropped = 0
    for out in sorted((work / "out").glob("*.json")):
        for appid, pairs in json.loads(out.read_text()).items():
            if appid not in strings or not isinstance(pairs, dict):
                continue
            good = {k: v for k, v in pairs.items()
                    if k in strings[appid] and acceptable(k, v, glyphs)}
            dropped += sum(v != k for k, v in pairs.items()) - len(good)
            if good:
                app = apps[appid]
                (ROOT / "translations" / f"{appid}.json").write_text(json.dumps(
                    {"repository": app["repository"], "revision": app["revision"],
                     "license": app["license"], "reviewed": False, "strings": good}, indent=1) + "\n")
                written += 1
    print("zapsano", written, "vyrazeno textu", dropped)


if __name__ == "__main__":
    command, folder = sys.argv[1], Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    if command == "check":
        check(folder, Path(sys.argv[3]))
    else:
        {"fetch": fetch, "extract": extract}[command](folder)
