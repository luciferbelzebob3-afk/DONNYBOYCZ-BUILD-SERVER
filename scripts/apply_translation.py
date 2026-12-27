"""Nahradi displejove retezce v C zdrojich podle translations/<appid>.json.

Vymenuje se jen cely retezcovy literal. Kdyz nektery retezec ve zdroji chybi
nebo preklad porusi formatovaci parametry ci ASCII, nezapise se nic.
"""
import json
import re
import sys
from pathlib import Path

FORMAT = re.compile(r"%[-+ #0]*\d*(?:\.\d+)?(?:hh|h|ll|l|z)?[diouxXfcsp%]")
LITERAL = re.compile(r'(?m)^[ \t]*#[ \t]*include[^\n]*|//[^\n]*|/\*[\s\S]*?\*/|\'(?:\\.|[^\'\\\n])*\'|"((?:\\.|[^"\\\n])*)"')


def apply(source: Path, strings: dict[str, str]) -> None:
    for old, new in strings.items():
        plain = new.replace("\\n", "")  # jedina povolena escape sekvence je \n
        if not (new.isascii() and new.isprintable()) or '"' in plain or "\\" in plain:
            raise ValueError(f"neplatny preklad: {new!r}")
        if FORMAT.findall(old) != FORMAT.findall(new) or old.count("\\n") != new.count("\\n"):
            raise ValueError(f"jine formatovaci parametry: {old!r}")
    found, changed = set(), {}

    def replace(match):
        text = match.group(1)
        if text is None or text not in strings:
            return match.group(0)
        found.add(text)
        return f'"{strings[text]}"'

    for path in sorted(source.rglob("*.c")):
        if path.is_symlink():
            continue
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
    apply(Path(sys.argv[2]), json.loads(Path(sys.argv[1]).read_text())["strings"])
