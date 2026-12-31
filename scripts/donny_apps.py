"""Sestavi katalog aplikaci DONNY BOY: kompatibilni FAP z vice zdroju.

Kazda aplikace se zkompiluje proti SDK posledniho vydani DONNY BOY CZ. Meni se
jen displejove texty, a to podle schvaleneho translations/<appid>.json. Do katalogu se dostane jen aplikace,
ktera
  * ma licenci povolujici sireni (config/license-policy.json),
  * je externi FAP (FlipperAppType.EXTERNAL) a
  * se pro API DONNY BOY opravdu sestavi.

Tri kroky, kazdy samostatny prikaz, aby sestaveni slo rozdelit do vice uloh:

  plan     vybere vydani DONNY BOY, projde inventar zdroju, overi licence a
           rozdeli aplikace k sestaveni do skupin (shards)
  build    sestavi jednu skupinu s uFBT a vydanym SDK
  publish  nahraje FAP do vydani build serveru a zapise
           distribution/donny-apps.json, ktery cte Android aplikace
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from apply_translation import apply as apply_translation  # noqa: E402

FIRMWARE_REPO = "luciferbelzebob3-afk/DONNYBOYCZ"
INVENTORY = ROOT / "distribution/source-catalog.json"
# Vlastni aplikace DONNY BOY; inventar zdroju se kazdy den prepisuje, tohle ne.
OWN_APPS = ROOT / "config/own-apps.json"
OUTPUT = ROOT / "distribution/donny-apps.json"
LICENSE_POLICY = ROOT / "config/license-policy.json"
TARGET = "f7"
TRANSLATIONS = ROOT / "translations"
DESCRIPTIONS_CS = ROOT / "distribution/descriptions-cs.json"
DEFAULT_ICON = ROOT / "assets/donny_default_icon.png"
SCHEMA_VERSION = 2


def descriptions_cs() -> dict[str, str]:
    if not DESCRIPTIONS_CS.is_file():
        return {}
    return json.loads(DESCRIPTIONS_CS.read_text())


def assign_default_icon(work: Path, fam_text: str) -> bool:
    """Kdyz aplikace nema vlastni fap_icon, pridel jí vychozi ikonu DONNY BOY."""
    if "fap_icon" in fam_text:
        return False
    (work / "assets").mkdir(exist_ok=True)
    shutil.copy(DEFAULT_ICON, work / "assets" / "donny_default_icon.png")
    patched = re.sub(
        r"(\n[ \t]*appid=[^\n]*\n)",
        r'\1    fap_icon="assets/donny_default_icon.png",\n',
        fam_text, count=1,
    )
    if patched == fam_text:
        raise ValueError("nelze pridat fap_icon do application.fam")
    (work / "application.fam").write_text(patched)
    return True

# GitHub dovoli nejvys 1000 souboru v jednom vydani.
ASSETS_PER_RELEASE = 900

# Poradi zdroju pri duplicite stejneho appid: vlastni aplikace, oficialni katalog Flipperu ma
# prednost, potom oficialni sbirka good-faps, all-the-plugins (Unleashed, ze
# ktereho DONNY BOY vychazi) a nakonec sbirky ostatnich firmwaru.
SOURCE_PRIORITY = {
    "donny": -1,
    "official": 0,
    "flipperdevices/flipperzero-good-faps": 1,
    "unleashed": 2,
    "Next-Flip/Momentum-Firmware": 3,
    "RogueMaster/flipperzero-firmware-wPlugins": 4,
}

CATEGORY_KEYS = {
    "subghz", "rfid", "nfc", "infrared", "gpio", "ibutton", "usb", "games",
    "media", "tools", "bluetooth",
}

SAFE_ID = re.compile(r"^[A-Za-z0-9_.-]+$")
SAFE_REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SAFE_SHA = re.compile(r"^[0-9a-f]{40}$")


# --------------------------------------------------------------------- GitHub

def github(path: str, *, token: str | None = None, accept: str | None = None):
    headers = {"Accept": accept or "application/vnd.github+json",
               "User-Agent": "donny-apps"}
    token = token or os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request("https://api.github.com/" + path, headers=headers)
    for attempt in range(7):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            # Druhotny rate limit GITHUB_TOKENu vraci 403/429 i kdyz hlavni kvota
            # zbyva; drzi se desitky sekund, proto delsi a vic opakovani. Pokud
            # hlavicka rika, za jak dlouho se smi zkusit znovu, ridime se ji.
            if error.code in (403, 429, 500, 502, 503) and attempt < 6:
                retry_after = error.headers.get("Retry-After")
                reset = error.headers.get("X-RateLimit-Reset")
                wait = 10 * (attempt + 1)
                if retry_after and retry_after.isdigit():
                    wait = min(int(retry_after), 90)
                elif reset and reset.isdigit():
                    wait = min(max(int(reset) - int(time.time()), 0) + 1, 90)
                time.sleep(wait)
                continue
            raise
    return None


def download(url: str, target: Path, limit: int = 256 * 1024 * 1024) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "donny-apps"})
    with urllib.request.urlopen(request, timeout=120) as response, target.open("wb") as out:
        total = 0
        while chunk := response.read(1 << 20):
            total += len(chunk)
            if total > limit:
                raise ValueError(f"{url} is larger than {limit} bytes")
            out.write(chunk)


# -------------------------------------------------------------------- firmware

def latest_firmware(fetch=github) -> dict:
    """Posledni stabilni vydani DONNY BOY a jeho SDK."""
    release = fetch(f"repos/{FIRMWARE_REPO}/releases/latest")
    if not isinstance(release, dict):
        raise SystemExit("Vydani DONNY BOY nelze nacist")
    tag = release.get("tag_name", "")
    version = tag.removeprefix("v")
    if not re.fullmatch(r"\d+\.\d+\.\d+a?", version):
        raise SystemExit(f"Neocekavany tag vydani: {tag!r}")
    sdk = sums = None
    for asset in release.get("assets", []):
        name = asset.get("name", "")
        url = asset.get("browser_download_url", "")
        if not url.startswith(f"https://github.com/{FIRMWARE_REPO}/releases/download/"):
            continue
        if name == f"flipper-z-{TARGET}-sdk-{version}.zip":
            sdk = url
        elif name == "SHA256SUMS.txt":
            sums = url
    if not sdk or not sums:
        raise SystemExit(f"Vydani {tag} nema SDK nebo SHA256SUMS.txt")
    return {"firmware": version, "tag": tag, "sdk_url": sdk, "checksums_url": sums}


def sdk_api(archive: Path) -> str:
    """Verze API, kterou SDK nabizi, z jeho api_symbols.csv."""
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            if name.endswith(f"targets/{TARGET}/api_symbols.csv"):
                for line in z.read(name).decode(errors="replace").splitlines():
                    parts = line.split(",")
                    if len(parts) >= 3 and parts[0] == "Version":
                        if re.fullmatch(r"\d+\.\d+", parts[2]):
                            return parts[2]
    raise SystemExit("SDK nema api_symbols.csv s verzi API")


def fetch_sdk(firmware: dict, directory: Path) -> Path:
    """Stahne SDK a overi ho proti SHA256SUMS.txt vydani."""
    directory.mkdir(parents=True, exist_ok=True)
    archive = directory / "sdk.zip"
    sums = directory / "SHA256SUMS.txt"
    download(firmware["sdk_url"], archive)
    download(firmware["checksums_url"], sums, limit=1024 * 1024)
    name = firmware["sdk_url"].rsplit("/", 1)[1]
    expected = None
    for line in sums.read_text().splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].lstrip("*") == name:
            expected = parts[0].lower()
    actual = hashlib.sha256(archive.read_bytes()).hexdigest()
    if expected is None or actual != expected:
        raise SystemExit(f"Kontrolni soucet SDK {name} nesouhlasi")
    return archive


# --------------------------------------------------------------------- licence

def allowed_licenses() -> set[str]:
    policy = json.loads(LICENSE_POLICY.read_text())
    return {spdx for group in policy.values() for spdx in group}


def normalize_spdx(spdx: str | None) -> str | None:
    """GitHub hlasi GPL bez -only/-or-later ("GPL-3.0"); politika je pise cele."""
    if spdx in {"GPL-2.0", "GPL-3.0", "LGPL-2.1", "LGPL-3.0", "AGPL-3.0"}:
        return spdx + "-only"
    return spdx


def repository_license(repository: str, revision: str, fetch=github) -> str | None:
    """SPDX licence repozitare v dane revizi, jak ji rozpozna GitHub."""
    data = fetch(f"repos/{repository}/license?ref={revision}")
    if not isinstance(data, dict):
        return None
    spdx = (data.get("license") or {}).get("spdx_id")
    return spdx if spdx and spdx != "NOASSERTION" else None


# ----------------------------------------------------------------------- preklad

def translation_for(item: dict) -> dict | None:
    """Schvaleny preklad aplikace z tohoto repozitare, jinak None.

    Revize se lisit smi: v kolekcich (RogueMaster) ji meni kazdy commit, i kdyz
    se aplikace sama nezmenila. Jestli preklad sedi i na novejsi zdroj, overi
    az sestaveni (check_newer_source a apply_translation).
    """
    path = TRANSLATIONS / f"{item['id']}.json"
    if not path.is_file():
        return None
    data = json.loads(path.read_text())
    if data.get("reviewed") is not True:
        return None
    # Zdroj aplikace se v inventari obcas presune (sbirka -> samostatny repo), ale
    # jde o tyz kod. Preklad se proto paruje podle appid, ne podle repozitare; ze
    # vsechny texty v tom zdroji jeste jsou a porad jde o displej, overi
    # check_newer_source a apply_translation, jinak se sestavi original.
    return {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "revision": data.get("revision"), "strings": data["strings"],
            "files": data.get("files")}


def check_newer_source(work: Path, strings: dict[str, str],
                       files: list[str] | None = None) -> None:
    """V jine revizi nesmi byt prekladany retezec zaroven klic, cesta nebo log.

    Ze tam vsechny retezce jeste jsou, hlida apply_translation.
    """
    from batch_translate import technical_texts
    changed = set(strings) & technical_texts(work, files)
    if changed:
        raise ValueError(f"v nove revizi uz nejde o texty displeje: {sorted(changed)}")


def license_files(app: Path, tree: Path) -> list[Path]:
    names = ("license", "licence", "copying", "notice", "copyright")
    return [p for d in dict.fromkeys((app, tree)) for p in sorted(d.iterdir())
            if p.is_file() and not p.is_symlink() and p.name.lower().startswith(names)]


def source_bundle(work: Path, app: Path, tree: Path, target: Path) -> None:
    """Upraveny zdroj a licence, ktere se sireji spolu s prelozenym FAP."""
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(work.rglob("*")):
            if p.is_file() and not p.is_symlink() and ".git" not in p.relative_to(work).parts:
                z.write(p, "source/" + p.relative_to(work).as_posix())
        for p in license_files(app, tree):
            z.write(p, "licenses/" + p.relative_to(tree).as_posix())


# ------------------------------------------------------------------------ plan

def candidates(inventory: list[dict]) -> list[dict]:
    """Jedna polozka na appid, ze zdroje s nejvyssi prioritou."""
    best: dict[str, dict] = {}
    for app in inventory:
        source = app.get("source")
        if source not in SOURCE_PRIORITY:
            continue
        appid, repo, rev = app.get("id"), app.get("repository"), app.get("revision")
        subdir = app.get("subdir") or "."
        if not (isinstance(appid, str) and SAFE_ID.match(appid)):
            continue
        if not (isinstance(repo, str) and SAFE_REPO.match(repo)):
            continue
        if not (isinstance(rev, str) and SAFE_SHA.match(rev)):
            continue
        if subdir.startswith("/") or ".." in Path(subdir).parts:
            continue
        item = {
            "id": appid,
            "repository": repo,
            "revision": rev,
            "subdir": subdir,
            "source": source,
            "category": app.get("category") if app.get("category") in CATEGORY_KEYS else "tools",
        }
        if source == "donny" and app.get("language") == "cs":
            item["language"] = "cs"  # Cesky uz v puvodnim zdroji, bez prekladu.
        current = best.get(appid)
        if current is None or SOURCE_PRIORITY[source] < SOURCE_PRIORITY[current["source"]]:
            best[appid] = item
    return [best[k] for k in sorted(best)]


def reusable(previous: dict | None, firmware: str, api: str) -> dict[str, dict]:
    """Drive sestavene aplikace, ktere se pro stejne SDK nemusi stavet znovu."""
    if not previous or previous.get("firmware") != firmware or previous.get("api") != api:
        return {}
    return {
        app["id"]: app
        for app in previous.get("applications", [])
        if isinstance(app, dict) and app.get("id")
    }


def make_plan(inventory, firmware, api, previous, license_of, shards: int,
              limit: int | None = None) -> dict:
    allowed = allowed_licenses()
    keep = reusable(previous, firmware["firmware"], api)
    licenses: dict[tuple[str, str], str | None] = {}
    build, reused, skipped = [], [], []
    for item in candidates(inventory):
        key = (item["repository"], item["revision"])
        if key not in licenses:
            licenses[key] = license_of(*key)
        spdx = normalize_spdx(licenses[key])
        if spdx not in allowed:
            skipped.append({**item, "reason": f"licence {spdx or 'nenalezena'}"})
            continue
        item["license"] = spdx
        translation = translation_for(item)
        if translation:
            item["translation"] = translation["sha256"]
        old = keep.get(item["id"])
        if (old and all(old.get(k) == item[k] for k in ("repository", "revision", "subdir"))
                and old.get("translation") == item.get("translation")):
            reused.append(old)
            continue
        build.append(item)
    if limit is not None:
        # Zkouska na pull requestu ma vzdy zahrnout vlastni aplikace a navic vsechny
        # nove a zmenene preklady, jinak by se preklad poprve stavel az pri vydani.
        published = {a["id"]: a.get("translation") for a in (previous or {}).get("applications", [])}
        build.sort(key=lambda i: i["source"] != "donny")
        build = build[:limit] + [
            i for i in build[limit:]
            if i.get("translation") and i["translation"] != published.get(i["id"])]
    # Skupiny podle repozitare, aby kazda uloha stahovala co nejmene zdroju.
    build.sort(key=lambda i: (i["repository"], i["subdir"]))
    shards = max(1, min(shards, len(build) or 1))
    size = -(-len(build) // shards) if build else 0
    groups = [build[i * size:(i + 1) * size] for i in range(shards)] if build else [[]]
    return {
        "firmware": firmware,
        "api": api,
        "target": TARGET,
        "shards": groups,
        "reused": reused,
        "skipped": skipped,
    }


# ----------------------------------------------------------------------- build

def fam_fields(text: str, appid: str) -> dict | None:
    """Metadata externi aplikace z application.fam; manifest se nespousti."""
    tree = ast.parse(text)
    for node in tree.body:
        if not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)):
            continue
        call = node.value
        if not (isinstance(call.func, ast.Name) and call.func.id == "App"):
            continue
        fields = {}
        for kw in call.keywords:
            try:
                fields[kw.arg] = ast.literal_eval(kw.value)
            except ValueError:
                if isinstance(kw.value, ast.Attribute):
                    fields[kw.arg] = kw.value.attr
        if fields.get("appid") != appid or fields.get("apptype") != "EXTERNAL":
            continue
        version = fields.get("fap_version")
        if isinstance(version, tuple):
            version = ".".join(str(v) for v in version)
        return {
            "name": str(fields.get("name") or appid),
            "version": str(version) if version else "",
            "fap_category": str(fields.get("fap_category") or ""),
            "description": str(fields.get("fap_description") or ""),
            "author": str(fields.get("fap_author") or ""),
        }
    return None


def checkout(repository: str, revision: str, subdirs: list[str], target: Path) -> None:
    """Ridke stazeni jen potrebnych adresaru jedne revize."""
    def git(*args):
        subprocess.run(["git", *args], cwd=target, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=1800)
    target.mkdir(parents=True)
    git("init", "-q")
    git("remote", "add", "origin", f"https://github.com/{repository}.git")
    git("config", "core.symlinks", "false")
    if "." not in subdirs:
        git("sparse-checkout", "set", "--no-cone", *[f"/{s}/" for s in subdirs],
            "/LICENSE*", "/LICENCE*", "/COPYING*", "/NOTICE*")
    git("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", revision)
    git("checkout", "-q", "FETCH_HEAD")


def setup_ufbt(sdk: Path, home: Path, env: dict) -> None:
    from ufbt_setup import normalize
    env["UFBT_HOME"] = str(home)
    subprocess.run(["ufbt", "update", "--hw-target", TARGET, "--local", str(sdk)],
                   env=env, check=True, timeout=900)
    # SDK DONNY BOY nese v priznaku -DFW_ORIGIN mezeru ("DONNY BOY").
    print(json.dumps(normalize(str(home))))


def build_one(item: dict, tree: Path, env: dict, out: Path, translate: bool = True) -> dict:
    app = (tree / item["subdir"]).resolve()
    if not app.is_relative_to(tree.resolve()) or not app.is_dir():
        raise RuntimeError("adresar aplikace chybi")
    fam = app / "application.fam"
    if not fam.is_file() or fam.is_symlink():
        raise RuntimeError("chybi application.fam")
    meta = fam_fields(fam.read_text(errors="replace"), item["id"])
    if meta is None:
        raise RuntimeError("neni externi FAP")
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp) / item["id"]
        shutil.copytree(app, work, symlinks=False, ignore_dangling_symlinks=True)
        icon = "original"
        if assign_default_icon(work, fam.read_text(errors="replace")):
            icon = "default"
        translated = None
        translation = translation_for(item) if translate else None
        if translation:
            try:
                if not license_files(app, tree.resolve()):
                    raise ValueError("chybi soubor s licenci")
                if translation["revision"] != item["revision"]:
                    check_newer_source(work, translation["strings"], translation["files"])
                apply_translation(work, translation["strings"], translation["files"])
                source_bundle(work, app, tree.resolve(), out / f"{item['id']}-source.zip")
                translated = translation["sha256"]
            except ValueError as error:
                # Radeji original nez zadna aplikace.
                print("PREKLAD NEPOUZIT", item["id"], error)
        result = subprocess.run(["ufbt"], cwd=work, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, errors="replace",
                                timeout=900)
        if result.returncode != 0 and translated:
            print("PREKLAD NEPOUZIT", item["id"], "sestaveni s nim selhalo")
            (out / f"{item['id']}-source.zip").unlink()
            return build_one(item, tree, env, out, translate=False)
        if result.returncode != 0:
            raise RuntimeError("sestaveni selhalo: " + result.stdout[-1500:])
        fap = work / "dist" / f"{item['id']}.fap"
        if not fap.is_file() or fap.is_symlink():
            raise RuntimeError("sestaveni nevytvorilo " + fap.name)
        data = fap.read_bytes()
    (out / f"{item['id']}.fap").write_bytes(data)
    item = {k: v for k, v in item.items() if k != "translation"}
    if translated:
        item.update(translation=translated, language="cs")
    return {**item, **meta, "icon": icon, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}


def run_build(plan: dict, shard: int, out: Path) -> None:
    items = plan["shards"][shard]
    out.mkdir(parents=True, exist_ok=True)
    built, failed = [], []
    if items:
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            sdk = fetch_sdk(plan["firmware"], temp / "sdk")
            if sdk_api(sdk) != plan["api"]:
                raise SystemExit("API SDK se od planu lisi")
            env = {k: v for k, v in os.environ.items()
                   if k in {"PATH", "HOME", "LANG", "LC_ALL", "TMPDIR"}}
            setup_ufbt(sdk, temp / "ufbt", env)
            by_repo: dict[tuple[str, str], list[dict]] = {}
            for item in items:
                by_repo.setdefault((item["repository"], item["revision"]), []).append(item)
            for n, ((repo, rev), group) in enumerate(by_repo.items()):
                tree = temp / f"src{n}"
                try:
                    checkout(repo, rev, sorted({i["subdir"] for i in group}), tree)
                except Exception as error:  # noqa: BLE001 - zapsano do failed
                    failed += [{**i, "reason": f"stazeni selhalo: {error}"} for i in group]
                    continue
                for item in group:
                    try:
                        built.append(build_one(item, tree, env, out))
                        print("OK  ", item["id"])
                    except Exception as error:  # noqa: BLE001 - zapsano do failed
                        failed.append({**item, "reason": str(error)[-2000:]})
                        print("FAIL", item["id"], str(error)[:200])
                shutil.rmtree(tree, ignore_errors=True)
    (out / "built.json").write_text(json.dumps(built, indent=1))
    (out / "failed.json").write_text(json.dumps(failed, indent=1))
    print(f"shard {shard}: {len(built)} sestaveno, {len(failed)} selhalo")


# --------------------------------------------------------------------- publish

def release_tags(firmware: str, count: int) -> list[str]:
    return [f"apps-{firmware}-{n + 1}" for n in range(max(1, count))]


def catalog_entry(item: dict, url: str, updated_at: int) -> dict:
    cs = descriptions_cs().get(item["id"])
    return {
        "id": item["id"],
        "name": item.get("name") or item["id"],
        "version": item.get("version", ""),
        "category": item.get("category", "tools"),
        "description": cs or item.get("description", ""),
        "description_en": item.get("description", ""),
        "icon": item.get("icon", "original"),
        "author": item.get("author", ""),
        "repository": item["repository"],
        "revision": item["revision"],
        "subdir": item["subdir"],
        "license": item.get("license"),
        "source": item["source"],
        "download_url": url,
        "sha256": item["sha256"],
        "size": item["size"],
        "updated_at": updated_at,
        **({"language": item["language"]} if item.get("language") else {}),
        **({"language": "cs", "translation": item["translation"],
            "source_bundle_url": url.removesuffix(".fap") + "-source.zip"}
           if item.get("translation") else {}),
    }


def compose(plan: dict, built: list[dict], urls: dict[str, str], now: int) -> dict:
    apps = {app["id"]: app for app in plan["reused"]}
    for item in built:
        apps[item["id"]] = catalog_entry(item, urls[item["id"]], now)
    return {
        "schema_version": SCHEMA_VERSION,
        "firmware": plan["firmware"]["firmware"],
        "api": plan["api"],
        "target": plan["target"],
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)),
        "notice": "Aplikace jsou zkompilovane z puvodnich zdroju, s language=cs s "
                  "prelozenymi texty; licence a zdroj kazde aplikace jsou uvedeny u polozky.",
        "applications": [apps[k] for k in sorted(apps)],
    }


def upload(repo: str, tag: str, files: list[Path]) -> None:
    exists = subprocess.run(["gh", "release", "view", tag, "--repo", repo],
                            capture_output=True).returncode == 0
    if not exists:
        subprocess.run(["gh", "release", "create", tag, "--repo", repo, "--title",
                        f"Aplikace pro DONNY BOY ({tag})", "--notes",
                        "FAP zkompilovane proti SDK DONNY BOY CZ. "
                        "Zdroj a licence kazde aplikace jsou v distribution/donny-apps.json.",
                        "--latest=false"], check=True)
    # GitHub nahravani priloh obcas selze uprostred davky (prechodna 5xx, druhotny
    # rate limit). Davka ma --clobber, takze jeji opakovani je bezpecne: uz nahrane
    # prilohy se jen prepisou. Opakuje se proto kazda chyba, s rostouci prodlevou.
    for start in range(0, len(files), 50):
        batch = ["gh", "release", "upload", tag, "--repo", repo, "--clobber",
                 *map(str, files[start:start + 50])]
        for attempt in range(6):
            r = subprocess.run(batch, capture_output=True, text=True)
            if r.returncode == 0:
                break
            if attempt == 5:
                raise subprocess.CalledProcessError(r.returncode, batch, r.stdout, r.stderr)
            print(f"upload {tag} selhal (pokus {attempt + 1}), opakuji: "
                  f"{r.stderr.strip()[:200]}", file=sys.stderr)
            time.sleep(20 * (attempt + 1))
        time.sleep(2)


def run_publish(plan: dict, built_dirs: list[Path], repo: str, dry_run: bool) -> None:
    built, failed, files = [], [], {}
    # download-artifact rozbali jediny artefakt bez podadresare, vice artefaktu
    # kazdy do vlastniho - proto se hleda kazdy built.json pod zadanymi cestami.
    directories = sorted({p.parent for root in built_dirs for p in root.rglob("built.json")})
    if not directories:
        raise SystemExit("Zadny built.json k zverejneni")
    for directory in directories:
        for item in json.loads((directory / "built.json").read_text()):
            fap = directory / f"{item['id']}.fap"
            if hashlib.sha256(fap.read_bytes()).hexdigest() != item["sha256"]:
                raise SystemExit(f"{fap} se po sestaveni zmenil")
            built.append(item)
            files[item["id"]] = [fap]
            if item.get("translation"):
                files[item["id"]].append(directory / f"{item['id']}-source.zip")
        failed += json.loads((directory / "failed.json").read_text())
    built.sort(key=lambda i: i["id"])
    firmware = plan["firmware"]["firmware"]
    # Nove FAP do vydani, ktera jeste nejsou plna, aby stare odkazy zustaly.
    # Odhad z plan["reused"] muze byt pod skutecnym poctem priloh (napr. po
    # rucnim nahrani navic), takže se dorovna na skutecny pocet z GitHubu -
    # jinak publish spadne az pri uploadu na GitHubem tvrdy limit 1000.
    real_counts = {}
    if not dry_run:
        r = subprocess.run(["gh", "api", f"repos/{repo}/releases", "--paginate"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            for release in json.loads(r.stdout):
                if release["tag_name"].startswith(f"apps-{firmware}-"):
                    real_counts[release["tag_name"]] = len(release["assets"])
    taken = {}
    for app in plan["reused"]:
        tag = app["download_url"].split("/releases/download/", 1)[1].split("/", 1)[0]
        taken[tag] = taken.get(tag, 0) + (2 if app.get("translation") else 1)
    for tag, count in real_counts.items():
        taken[tag] = max(taken.get(tag, 0), count)
    urls, uploads, n = {}, {}, 0
    for item in built:
        while True:
            tag = release_tags(firmware, n + 1)[n]
            if taken.get(tag, 0) + len(files[item["id"]]) <= ASSETS_PER_RELEASE:
                break
            n += 1
        taken[tag] = taken.get(tag, 0) + len(files[item["id"]])
        uploads.setdefault(tag, []).extend(files[item["id"]])
        urls[item["id"]] = f"https://github.com/{repo}/releases/download/{tag}/{item['id']}.fap"
    if not dry_run:
        for tag, paths in uploads.items():
            upload(repo, tag, paths)
    catalog = compose(plan, built, urls, int(time.time()))
    OUTPUT.write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n")
    report = ROOT / "distribution/donny-apps-report.json"
    report.write_text(json.dumps({
        "firmware": firmware,
        "api": plan["api"],
        "published": len(catalog["applications"]),
        "built_now": len(built),
        "failed": [{k: f[k] for k in ("id", "repository", "reason")} for f in failed],
        "skipped": [{k: s[k] for k in ("id", "repository", "reason")} for s in plan["skipped"]],
    }, indent=1, ensure_ascii=False) + "\n")
    print(f"katalog: {len(catalog['applications'])} aplikaci, nove {len(built)}, "
          f"selhalo {len(failed)}, bez licence {len(plan['skipped'])}")


# ------------------------------------------------------------------------ main

def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("plan")
    p.add_argument("output", type=Path)
    p.add_argument("--shards", type=int, default=12)
    p.add_argument("--limit", type=int)
    p.add_argument("--full", action="store_true", help="nepouzit drive sestavene FAP")
    b = sub.add_parser("build")
    b.add_argument("plan", type=Path)
    b.add_argument("shard", type=int)
    b.add_argument("output", type=Path)
    u = sub.add_parser("publish")
    u.add_argument("plan", type=Path)
    u.add_argument("built", type=Path, nargs="+")
    u.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    u.add_argument("--dry-run", action="store_true")
    a = parser.parse_args(argv)

    if a.command == "plan":
        firmware = latest_firmware()
        with tempfile.TemporaryDirectory() as temp:
            api = sdk_api(fetch_sdk(firmware, Path(temp)))
        inventory = [app for path in (INVENTORY, OWN_APPS)
                     for app in json.loads(path.read_text())["applications"]]
        previous = None if a.full or not OUTPUT.exists() else json.loads(OUTPUT.read_text())
        plan = make_plan(inventory, firmware, api, previous,
                         lambda r, v: repository_license(r, v), a.shards, a.limit)
        a.output.write_text(json.dumps(plan, indent=1))
        print(f"DONNY BOY {firmware['firmware']} API {api}: "
              f"{sum(map(len, plan['shards']))} k sestaveni, {len(plan['reused'])} beze zmeny, "
              f"{len(plan['skipped'])} bez povolene licence")
        github_output = os.environ.get("GITHUB_OUTPUT")
        if github_output:
            with open(github_output, "a") as out:
                out.write("shards=" + json.dumps(list(range(len(plan["shards"])))) + "\n")
    elif a.command == "build":
        run_build(json.loads(a.plan.read_text()), a.shard, a.output)
    else:
        if not SAFE_REPO.match(a.repo):
            raise SystemExit("Chybi --repo")
        run_publish(json.loads(a.plan.read_text()), a.built, a.repo, a.dry_run)


if __name__ == "__main__":
    main()
