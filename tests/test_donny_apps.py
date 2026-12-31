import io, json, sys, tempfile, unittest, zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import donny_apps as d

SHA = "a" * 40
FIRMWARE = {"firmware": "1.0.7", "tag": "v1.0.7", "sdk_url": "u", "checksums_url": "c"}


def app(appid, source="unleashed", repo="owner/repo", category="games", subdir="apps/x"):
    return {"id": appid, "repository": repo, "revision": SHA, "subdir": subdir,
            "source": source, "category": category}


class CandidatesTest(unittest.TestCase):
    def test_one_entry_per_app_from_the_best_source(self):
        picked = d.candidates([
            app("snake", source="RogueMaster/flipperzero-firmware-wPlugins", repo="rm/fw"),
            app("snake", source="official", repo="author/snake"),
            app("clock", source="Next-Flip/Momentum-Firmware"),
        ])
        self.assertEqual([(a["id"], a["repository"]) for a in picked],
                         [("clock", "owner/repo"), ("snake", "author/snake")])

    def test_own_app_wins_and_keeps_its_language(self):
        picked = d.candidates([
            app("delapp", source="official", repo="author/delapp"),
            {**app("delapp", source="donny", repo="own/fw"), "language": "cs"},
            {**app("other"), "language": "cs"},
        ])
        self.assertEqual([(a["repository"], a.get("language")) for a in picked],
                         [("own/fw", "cs"), ("owner/repo", None)])

    def test_own_apps_file_is_valid(self):
        rows = json.loads(d.OWN_APPS.read_text())["applications"]
        self.assertEqual(len(d.candidates(rows)), len(rows))

    def test_unsafe_or_unknown_rows_are_dropped(self):
        rows = [app("ok"), app("bad id"), app("disc", source="discovery"),
                app("up", subdir="../x"), {**app("rev"), "revision": "main"},
                app("cat", category="weird")]
        picked = d.candidates(rows)
        self.assertEqual([a["id"] for a in picked], ["cat", "ok"])
        self.assertEqual(picked[0]["category"], "tools")


class PlanTest(unittest.TestCase):
    def licenses(self, mapping):
        return lambda repo, rev: mapping.get(repo)

    def test_only_licensed_apps_are_built(self):
        plan = d.make_plan(
            [app("a", repo="mit/a"), app("b", repo="none/b"), app("c", repo="gpl/c")],
            FIRMWARE, "88.39", None,
            self.licenses({"mit/a": "MIT", "gpl/c": "GPL-3.0"}), shards=4)
        built = [i["id"] for s in plan["shards"] for i in s]
        self.assertEqual(sorted(built), ["a", "c"])
        self.assertEqual([s["id"] for s in plan["skipped"]], ["b"])
        self.assertEqual(len(plan["shards"]), 2)

    def test_own_apps_survive_the_smoke_limit(self):
        plan = d.make_plan([app("a"), app("z", source="donny")], FIRMWARE, "88.39", None,
                           self.licenses({"owner/repo": "MIT"}), shards=1, limit=1)
        self.assertEqual([i["id"] for i in plan["shards"][0]], ["z"])

    def test_unchanged_apps_are_reused_for_the_same_sdk(self):
        previous = {"firmware": "1.0.7", "api": "88.39", "applications": [
            {**app("a", repo="mit/a"), "download_url": "x"}]}
        plan = d.make_plan([app("a", repo="mit/a")], FIRMWARE, "88.39", previous,
                           self.licenses({"mit/a": "MIT"}), shards=3)
        self.assertEqual(plan["reused"][0]["id"], "a")
        self.assertEqual(plan["shards"], [[]])
        newer_sdk = d.make_plan([app("a", repo="mit/a")], FIRMWARE, "88.40", previous,
                                self.licenses({"mit/a": "MIT"}), shards=3)
        self.assertEqual(newer_sdk["reused"], [])


class FamTest(unittest.TestCase):
    FAM = '''
App(
    appid="snake",
    name="Snake Game",
    apptype=FlipperAppType.EXTERNAL,
    fap_version=(1, 4),
    fap_category="Games",
    fap_description="Classic",
    fap_author="someone",
)
App(appid="helper", apptype=FlipperAppType.PLUGIN)
'''

    def test_reads_an_external_app_without_running_it(self):
        self.assertEqual(d.fam_fields(self.FAM, "snake"), {
            "name": "Snake Game", "version": "1.4", "fap_category": "Games",
            "description": "Classic", "author": "someone"})

    def test_a_plugin_is_not_an_app(self):
        self.assertIsNone(d.fam_fields(self.FAM, "helper"))
        self.assertIsNone(d.fam_fields(self.FAM, "missing"))


class SdkTest(unittest.TestCase):
    def test_api_comes_from_the_symbol_table(self):
        with tempfile.TemporaryDirectory() as t:
            path = Path(t) / "sdk.zip"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("sdk_headers/f7_sdk/targets/f7/api_symbols.csv",
                           "entry,status,name,type,params\nVersion,+,88.39,,\n")
            self.assertEqual(d.sdk_api(path), "88.39")

    def test_latest_firmware_needs_an_sdk(self):
        base = f"https://github.com/{d.FIRMWARE_REPO}/releases/download/v1.0.7/"
        release = {"tag_name": "v1.0.7", "assets": [
            {"name": "flipper-z-f7-sdk-1.0.7.zip", "browser_download_url": base + "flipper-z-f7-sdk-1.0.7.zip"},
            {"name": "SHA256SUMS.txt", "browser_download_url": base + "SHA256SUMS.txt"}]}
        fw = d.latest_firmware(lambda path: release)
        self.assertEqual(fw["firmware"], "1.0.7")
        release["assets"] = release["assets"][1:]
        with self.assertRaises(SystemExit):
            d.latest_firmware(lambda path: release)


class ComposeTest(unittest.TestCase):
    def test_czech_original_is_marked_without_a_translation(self):
        item = {**app("x", source="donny"), "language": "cs", "sha256": "0", "size": 1}
        entry = d.catalog_entry(item, "https://e/x.fap", 1)
        self.assertEqual(entry["language"], "cs")
        self.assertNotIn("source_bundle_url", entry)

    def test_catalog_lists_reused_and_new_apps(self):
        plan = {"firmware": FIRMWARE, "api": "88.39", "target": "f7",
                "reused": [{"id": "old", "download_url": "x"}], "skipped": []}
        built = [{**app("new"), "license": "MIT", "name": "New", "version": "1",
                  "description": "", "author": "", "sha256": "b" * 64, "size": 10}]
        catalog = d.compose(plan, built, {"new": "https://github.com/o/r/releases/download/apps-1.0.7-1/new.fap"}, 0)
        self.assertEqual([a["id"] for a in catalog["applications"]], ["new", "old"])
        entry = catalog["applications"][0]
        self.assertEqual(entry["license"], "MIT")
        self.assertEqual(entry["category"], "games")
        self.assertEqual(catalog["api"], "88.39")
        self.assertEqual(catalog["schema_version"], 2)


class PublishTest(unittest.TestCase):
    def test_finds_shards_with_or_without_a_subdirectory(self):
        plan = {"firmware": FIRMWARE, "api": "88.39", "target": "f7", "reused": [], "skipped": []}
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            for shard, appid in (("", "a"), ("donny-apps-shard-1", "b")):
                folder = root / shard
                folder.mkdir(exist_ok=True)
                data = appid.encode()
                (folder / f"{appid}.fap").write_bytes(data)
                (folder / "built.json").write_text(json.dumps([{
                    **app(appid), "license": "MIT", "sha256": d.hashlib.sha256(data).hexdigest(),
                    "size": 1}]))
                (folder / "failed.json").write_text("[]")
            out = root / "catalog.json"
            report = root / "report.json"
            old = (d.OUTPUT, d.ROOT)
            d.OUTPUT, d.ROOT = out, root
            (root / "distribution").mkdir()
            try:
                d.run_publish(plan, [root], "o/r", dry_run=True)
            finally:
                d.OUTPUT, d.ROOT = old
            catalog = json.loads(out.read_text())
            self.assertEqual([a["id"] for a in catalog["applications"]], ["a", "b"])
            self.assertTrue(catalog["applications"][0]["download_url"].endswith(
                "/releases/download/apps-1.0.7-1/a.fap"))


class Translation(unittest.TestCase):
    def test_reviewed_translation_applies_across_a_source_move(self):
        item = {"id": "a", "repository": "o/r", "revision": "1" * 40}
        with tempfile.TemporaryDirectory() as temp:
            old, d.TRANSLATIONS = d.TRANSLATIONS, Path(temp)
            try:
                data = {"repository": "o/r", "revision": "1" * 40, "reviewed": False, "strings": {}}
                path = Path(temp) / "a.json"
                path.write_text(json.dumps(data))
                self.assertIsNone(d.translation_for(item))
                path.write_text(json.dumps({**data, "reviewed": True}))
                self.assertIsNotNone(d.translation_for(item))
                # Kolekce meni revizi kazdym commitem, preklad kvuli tomu nesmi zmizet.
                self.assertIsNotNone(d.translation_for({**item, "revision": "2" * 40}))
                # Zdroj se muze presunout do jineho repozitare se stejnym appid.
                self.assertIsNotNone(d.translation_for({**item, "repository": "o/jiny"}))
            finally:
                d.TRANSLATIONS = old

    def test_newer_source_must_still_show_the_texts(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            (work / "a.c").write_text('void f() { canvas_draw_str(c, 0, 0, "Score"); }')
            d.check_newer_source(work, {"Score": "Skore"})
            with self.assertRaises(ValueError):
                d.apply_translation(work, {"Score": "Skore", "Paused": "Pauza"})
            (work / "a.c").write_text('void f() { canvas_draw_str(c, 0, 0, "Score");\n'
                                      'flipper_format_read_uint32(f, "Score", &s, 1); }')
            with self.assertRaises(ValueError):
                d.check_newer_source(work, {"Score": "Skore"})

    def test_listed_files_may_be_cpp_and_headers(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            (work / "a.cpp").write_text('const char* a = "Score\\t→";')
            (work / "b.h").write_text('const char* b = "Score\\t→";')
            strings = {"Score\\t→": "Skore\\t→"}
            with self.assertRaises(ValueError):
                d.apply_translation(work, strings)
            d.apply_translation(work, strings, ["a.cpp"])
            self.assertIn("Skore", (work / "a.cpp").read_text())
            self.assertIn("Score", (work / "b.h").read_text())
            for files in (["chybi.h"], ["../a.cpp"]):
                with self.assertRaises(ValueError):
                    d.apply_translation(work, strings, files)
            for bad in ("Skore→", "Skore\\t←", "Skore\\n→"):
                with self.assertRaises(ValueError):
                    d.apply_translation(work, {"Score\\t→": bad}, ["b.h"])

    def test_smoke_run_builds_every_changed_translation(self):
        previous = {"firmware": "old", "api": "1.0", "applications": [
            {**app("same"), "translation": "1"}, {**app("changed"), "translation": "0"}]}
        hashes = {"same": "1", "changed": "1", "new": "1"}
        apps = [app(i) for i in ("a", "changed", "new", "plain", "same")]
        with mock.patch.object(d, "translation_for", lambda i: (
                {"sha256": hashes[i["id"]]} if i["id"] in hashes else None)):
            plan = d.make_plan(apps, FIRMWARE, "88.39", previous,
                               lambda repo, rev: "MIT", shards=1, limit=1)
        self.assertEqual({i["id"] for i in plan["shards"][0]}, {"a", "changed", "new"})

    def test_failed_build_with_translation_falls_back_to_the_original(self):
        item = {"id": "a", "repository": "o/r", "revision": "2" * 40, "subdir": "."}
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            tree, out, translations = temp / "tree", temp / "out", temp / "translations"
            for folder in (tree, out, translations):
                folder.mkdir()
            (tree / "LICENSE").write_text("MIT")
            (tree / "application.fam").write_text(
                'App(\n    appid="a",\n    name="A",\n    apptype=FlipperAppType.EXTERNAL,\n)\n')
            (tree / "a.c").write_text('void f() { canvas_draw_str(c, 0, 0, "Score"); }')
            (translations / "a.json").write_text(json.dumps({
                "repository": "o/r", "revision": "1" * 40, "reviewed": True,
                "strings": {"Score": "Skore"}}))

            def ufbt(command, cwd, **_):
                if "Skore" in (cwd / "a.c").read_text():
                    return mock.Mock(returncode=1, stdout="moc dlouhy text")
                (cwd / "dist").mkdir()
                (cwd / "dist/a.fap").write_bytes(b"fap")
                return mock.Mock(returncode=0, stdout="")

            with mock.patch.object(d, "TRANSLATIONS", translations), \
                    mock.patch.object(d.subprocess, "run", ufbt):
                built = d.build_one(item, tree, {}, out)
            self.assertNotIn("language", built)
            self.assertEqual([p.name for p in out.iterdir()], ["a.fap"])


if __name__ == "__main__":
    unittest.main()
