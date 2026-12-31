"""Nahradi displejove retezce v C zdrojich podle translations/<appid>.json.

Bez "files" v prekladu se meni soubory *.c, s nim jen vyjmenovane soubory (i C++
a hlavicky). Vymenuje se jen cely retezcovy literal. Kdyz nektery retezec ve zdroji chybi
nebo preklad porusi formatovaci parametry ci ASCII, nezapise se nic.
"""
import json
import re
import sys
from pathlib import Path

FORMAT = re.compile(r"%[-+ #0]*\d*(?:\.\d+)?(?:hh|h|ll|l|z)?[diouxXfcsp%]")
LITERAL = re.compile(r'(?m)^[ \t]*#[ \t]*include[^\n]*|//[^\n]*|/\*[\s\S]*?\*/|\'(?:\\.|[^\'\\\n])*\'|"((?:\\.|[^"\\\n])*)"')


ESCAPE = re.compile(r"\\.")


def source_files(source: Path, files: list[str] | None = None) -> list[Path]:
    """Soubory, ve kterych se smi prekladat; vyjmenovany soubor musi existovat."""
    if files is None:
        return [p for p in sorted(source.rglob("*.c")) if not p.is_symlink()]
    paths = []
    for name in files:
        path = source / name
        if (not path.is_file() or path.is_symlink()
                or not path.resolve().is_relative_to(source.resolve())):
            raise ValueError(f"soubor chybi: {name}")
        paths.append(path)
    return paths


def apply(source: Path, strings: dict[str, str], files: list[str] | None = None) -> None:
    for old, new in strings.items():
        # Escape sekvence a znaky mimo ASCII (sipky) jen takove, jake mel original.
        plain = ESCAPE.sub("", new)
        if (not new.isprintable() or any(not c.isascii() and c not in old for c in new)
                or '"' in plain or "\\" in plain
                or sorted(ESCAPE.findall(old)) != sorted(ESCAPE.findall(new))):
            raise ValueError(f"neplatny preklad: {new!r}")
        if FORMAT.findall(old) != FORMAT.findall(new):
            raise ValueError(f"jine formatovaci parametry: {old!r}")
    found, changed = set(), {}

    def replace(match):
        text = match.group(1)
        if text is None or text not in strings:
            return match.group(0)
        found.add(text)
        return f'"{strings[text]}"'

    for path in source_files(source, files):
        code = path.read_bytes().decode("utf-8", "surrogateescape")
        result = LITERAL.sub(replace, code)
        if result != code:
            changed[path] = result
    missing = set(strings) - found
    if missing:
        raise ValueError(f"retezce nenalezeny: {sorted(missing)}")
    for path, code in changed.items():
        path.write_bytes(code.encode("utf-8", "surrogateescape"))


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text())
    apply(Path(sys.argv[2]), data["strings"], data.get("files"))
