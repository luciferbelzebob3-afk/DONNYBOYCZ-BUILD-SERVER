"""Conservative merger validator for DONNY BOY CZ parallel FAP audits."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "parallel-audit.schema.json"
sys.path.insert(0, str(ROOT / "scripts"))
try:
    from license_policy import classify
except ImportError:  # pragma: no cover
    classify = None

TRANSLATION = {"TRANSLATION_ALLOWED", "TRANSLATION_REVIEW_REQUIRED", "TRANSLATION_BLOCKED"}
REDISTRIBUTION = {"REDISTRIBUTION_ALLOWED", "REDISTRIBUTION_REVIEW_REQUIRED", "REDISTRIBUTION_BLOCKED"}
UNKNOWN = {"", "NOASSERTION", "NONE", "OTHER"}
SHA40 = re.compile(r"^[0-9a-fA-F]{40}$")
SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")


def _issue(items, severity, code, identity, message):
    items.append({"severity": severity, "code": code, "identity": identity, "message": message})


def _unknown(value):
    return value is None or (isinstance(value, str) and value in UNKNOWN)


def _uri(value):
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _identity(app):
    return "{}@{}#{}".format(app.get("source_repository", "?"),
                              app.get("source_commit", "?"), app.get("app_path", "?"))


def validate_document(document, policy=None):
    """Return {valid, errors, warnings, summary}; does not make legal determinations."""
    errors, warnings = [], []
    if not isinstance(document, dict):
        _issue(errors, "error", "ROOT_TYPE", "document", "Kořen JSON musí být objekt.")
        return _result(errors, warnings)
    try:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        try:
            import jsonschema
            jsonschema.validate(document, schema)
        except ImportError:
            _basic_schema_checks(document, errors)
        except Exception as exc:
            _issue(errors, "error", "SCHEMA_INVALID", "document", str(exc))
    except (OSError, json.JSONDecodeError) as exc:
        _issue(errors, "error", "SCHEMA_UNAVAILABLE", "document", str(exc))

    apps = document.get("applications", [])
    if not isinstance(apps, list):
        _issue(errors, "error", "APPLICATIONS_TYPE", "document", "applications musí být pole.")
        return _result(errors, warnings)
    seen = {}
    for index, app in enumerate(apps):
        if not isinstance(app, dict):
            _issue(errors, "error", "APP_TYPE", str(index), "Záznam aplikace musí být objekt.")
            continue
        ident = _identity(app)
        key = (app.get("source_repository"), app.get("source_commit"), app.get("app_path"))
        if key in seen:
            _issue(errors, "error", "DUPLICATE_APP", ident,
                   "Stejná aplikace ze stejného zdroje a commitu už je v záznamu (index {}).".format(seen[key]))
        else:
            seen[key] = index

        spdx = app.get("license_spdx")
        if _unknown(spdx):
            _issue(warnings, "warning", "LICENSE_MISSING", ident,
                   "Licence aplikace není doložena; překlad i distribuce nesmí být povoleny.")
            if app.get("translation_status") == "TRANSLATION_ALLOWED":
                _issue(errors, "error", "TRANSLATION_WITHOUT_LICENSE", ident,
                       "TRANSLATION_ALLOWED nelze nastavit bez doložené licence.")
            if app.get("redistribution_status") == "REDISTRIBUTION_ALLOWED":
                _issue(errors, "error", "REDISTRIBUTION_WITHOUT_LICENSE", ident,
                       "REDISTRIBUTION_ALLOWED nelze nastavit bez doložené licence.")

        evidence = app.get("license_evidence") if isinstance(app.get("license_evidence"), dict) else {}
        evidence_urls = evidence.get("evidence_urls", [])
        license_files = evidence.get("license_files", [])
        if not isinstance(evidence_urls, list):
            evidence_urls = []
        if not isinstance(license_files, list):
            license_files = []
        origin_ok = any(_uri(url) for url in evidence_urls) or any(
            isinstance(item, dict) and isinstance(item.get("path"), str) and
            isinstance(item.get("sha256"), str) and SHA256.fullmatch(item["sha256"])
            for item in license_files)
        commit = app.get("source_commit")
        if (not app.get("source_repository") or not isinstance(commit, str) or
                not SHA40.fullmatch(commit) or not origin_ok):
            _issue(warnings, "warning", "PROVENANCE_INCOMPLETE", ident,
                   "Chybí ověřitelný původ: repozitář, 40znakový commit a URL důkazu nebo hash licenčního souboru.")

        license_classification = classify(spdx) if isinstance(spdx, str) and spdx and classify else None
        tstatus = app.get("translation_status")
        if tstatus not in TRANSLATION:
            _issue(errors, "error", "TRANSLATION_STATUS_INVALID", ident, "Neplatný stav překladu.")
        elif tstatus == "TRANSLATION_ALLOWED":
            if evidence.get("modification_permission") is not True:
                _issue(errors, "error", "TRANSLATION_PERMISSION_MISSING", ident,
                       "Překlad povolen bez výslovně doloženého oprávnění k úpravám.")
            if not classify:
                _issue(errors, "error", "TRANSLATION_LICENSE_POLICY_UNAVAILABLE", ident,
                       "Centrální licenční politika není dostupná; překlad nelze schválit.")
            elif (not isinstance(spdx, str) or not spdx or license_classification is None or
                  license_classification.get("status") != "review_required"):
                _issue(errors, "error", "TRANSLATION_LICENSE_POLICY_BLOCKED", ident,
                       "Překlad nelze povolit: licence není podle centrální politiky v přijatelné skupině notice.")
            if (not app.get("source_repository") or not isinstance(commit, str) or
                    not SHA40.fullmatch(commit) or not origin_ok or
                    not isinstance(app.get("app_path"), str) or
                    app.get("app_path", "").startswith("UPSTREAM_PATH_UNRESOLVED/") or
                    app.get("app_path") in {"", "UNKNOWN"}):
                _issue(errors, "error", "TRANSLATION_PROVENANCE_INCOMPLETE", ident,
                       "Překlad nelze povolit bez doloženého repozitáře, přesného commitu, cesty aplikace a licenčního důkazu.")

        rstatus = app.get("redistribution_status")
        if rstatus not in REDISTRIBUTION:
            _issue(errors, "error", "REDISTRIBUTION_STATUS_INVALID", ident, "Neplatný stav distribuce.")
        elif rstatus == "REDISTRIBUTION_ALLOWED":
            _check_distribution(app, evidence, errors, ident)

        dependencies = app.get("dependencies", [])
        for dep in dependencies if isinstance(dependencies, list) else []:
            if not isinstance(dep, dict) or _unknown(dep.get("license_spdx")):
                _issue(warnings, "warning", "DEPENDENCY_LICENSE_MISSING", ident,
                       "Alespoň jedna závislost nemá doloženou licenci.")
                break
        assets = app.get("assets", [])
        for asset in assets if isinstance(assets, list) else []:
            if (not isinstance(asset, dict) or _unknown(asset.get("license_spdx")) or
                    not asset.get("origin")):
                _issue(warnings, "warning", "ASSET_PROVENANCE_INCOMPLETE", ident,
                       "Alespoň jeden asset nemá doložený původ nebo licenci.")
                break

        if license_classification is not None:
            if license_classification["status"] == "blocked" and rstatus == "REDISTRIBUTION_ALLOWED":
                _issue(errors, "error", "LICENSE_POLICY_CONFLICT", ident,
                       "Distribuce povolena, ale centrální license_policy.py blokuje SPDX identifikátor.")
    return _result(errors, warnings)


def _check_distribution(app, evidence, errors, ident):
    for dependency in app.get("dependencies", []) if isinstance(app.get("dependencies"), list) else []:
        if not isinstance(dependency, dict) or _unknown(dependency.get("license_spdx")):
            _issue(errors, "error", "DISTRIBUTION_DEPENDENCY_INCOMPLETE", ident,
                   "Distribuci nelze povolit: závislost nemá doloženou licenci.")
            break
    for asset in app.get("assets", []) if isinstance(app.get("assets"), list) else []:
        if not isinstance(asset, dict) or _unknown(asset.get("license_spdx")) or not asset.get("origin"):
            _issue(errors, "error", "DISTRIBUTION_ASSET_INCOMPLETE", ident,
                   "Distribuci nelze povolit: asset nemá doloženou licenci a původ.")
            break
    required_true = ("copyright_preservation", "notice_review", "source_disclosure_review",
                     "compatibility_review")
    missing = [field for field in required_true if evidence.get(field) is not True]
    if missing:
        _issue(errors, "error", "DISTRIBUTION_OBLIGATIONS_INCOMPLETE", ident,
               "Distribuce povolena bez potvrzení: " + ", ".join(missing) + ".")
    approval = evidence.get("review_approval")
    if not isinstance(approval, dict) or approval.get("publication_allowed") is not True:
        _issue(errors, "error", "REVISION_APPROVAL_MISSING", ident,
               "Chybí výslovné schválení distribuce pro přesnou revizi.")
        return
    expected = {"source_repository": app.get("source_repository"),
                "source_commit": app.get("source_commit"), "app_path": app.get("app_path")}
    for field, value in expected.items():
        if approval.get(field) != value:
            _issue(errors, "error", "REVISION_APPROVAL_MISMATCH", ident,
                   "Schválení neodpovídá přesné revizi/podadresáři ({})".format(field))
    for field in ("dependency_review", "asset_review", "obligations_review"):
        if approval.get(field) != "passed":
            _issue(errors, "error", "DISTRIBUTION_REVIEW_INCOMPLETE", ident,
                   "Schválení neobsahuje {}=passed.".format(field))


def _basic_schema_checks(doc, errors):
    required = ("schema_version", "audit_source", "audit_generated_at", "source_repository",
                "source_branch", "source_commit", "applications")
    for field in required:
        if field not in doc:
            _issue(errors, "error", "SCHEMA_REQUIRED", "document", "Chybí povinné pole: " + field)
    if doc.get("schema_version") != 1:
        _issue(errors, "error", "SCHEMA_VERSION", "document", "schema_version musí být 1.")
    apps = doc.get("applications", [])
    if not isinstance(apps, list):
        _issue(errors, "error", "APPLICATIONS_TYPE", "document", "applications musí být pole.")
        return
    required_app = ("app_id", "name", "source_repository", "source_branch", "source_commit",
                    "upstream_url", "author", "app_path", "license_spdx", "license_evidence",
                    "dependencies", "assets", "translation_status", "redistribution_status", "review_notes")
    for index, app in enumerate(apps):
        if not isinstance(app, dict):
            _issue(errors, "error", "APP_TYPE", str(index), "Záznam aplikace musí být objekt.")
            continue
        for field in required_app:
            if field not in app:
                _issue(errors, "error", "APP_REQUIRED", str(index), "Chybí povinné pole: " + field)


def _result(errors, warnings):
    return {"valid": not errors, "errors": errors, "warnings": warnings,
            "summary": {"error_count": len(errors), "warning_count": len(warnings)}}


def validate_file(path):
    try:
        document = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return _result([{"severity": "error", "code": "JSON_SYNTAX", "identity": "document",
                         "message": "Neplatný JSON na řádku {}, sloupci {}: {}".format(exc.lineno, exc.colno, exc.msg)}], [])
    except OSError as exc:
        return _result([{"severity": "error", "code": "FILE_READ", "identity": "document", "message": str(exc)}], [])
    return validate_document(document)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Cesta k JSON souboru s výsledkem jednoho auditu.")
    parser.add_argument("--report", help="Volitelná cesta pro uložení reportu JSON.")
    args = parser.parse_args()
    result = validate_file(args.input)
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    print(rendered)
    if args.report:
        Path(args.report).write_text(rendered + "\n", encoding="utf-8")
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
