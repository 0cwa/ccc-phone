"""Behavior checks for event isolation, evidence preservation and field records.

Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import builtins
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
QUERY = ROOT / "scripts" / "query_kb.py"
VALIDATOR = ROOT / "scripts" / "validate_kb.py"
SCHEMA = ROOT / "schemas" / "field_test_record.schema.json"
TEMPLATE = ROOT / "templates" / "field_test_record.template.json"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_validator():
    spec = importlib.util.spec_from_file_location("ccc_phone_validate_kb", VALIDATOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


VALIDATE = load_validator()

try:
    import jsonschema
except ImportError:
    jsonschema = None


class QueryScopeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ccc-phone-query-")
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        source = {
            "id": "source-example", "label": "S001", "title": "Operator statement",
            "url": "https://example.org/telephony", "source_date": "2026-11-26",
        }
        self.claims = []
        for cid, scopes, kind in (
            ("current", ["40C3"], "published_plan"),
            ("historical", ["39C3"], "historical_documentation"),
            ("generic", ["EVENTPHONE-general"], "documented_guidance"),
            ("mixed-history", ["39C3", "EVENTPHONE-general"], "historical_documentation"),
            ("epvpn", ["EPVPN"], "documented_guidance"),
        ):
            self.claims.append({
                "id": cid, "subject": "SIP test", "predicate": "status", "object": cid,
                "topic": "sip_core", "scope_ids": scopes, "scope_description": "Fixture scope",
                "evidence_kind": kind, "source_ids": [source["id"]],
                "retrieved_at": "2026-11-26", "qualification": "Plan, not an observed result.",
                "confidence_in_source_reading": "high", "runtime_verified_by_this_research": False,
            })
        write_json(self.directory / "claims.json", {"as_of": "2026-11-26", "claims": self.claims})
        write_json(self.directory / "sources.json", {"as_of": "2026-11-26", "sources": [source]})

    def run_query(self, *args, directory_option="--data-dir"):
        return subprocess.run(
            [sys.executable, str(QUERY), directory_option, str(self.directory), *args],
            cwd=self.directory, text=True, capture_output=True, check=False,
        )

    def results(self, *args, directory_option="--data-dir"):
        result = self.run_query(*args, "--json", "--limit", "0", directory_option=directory_option)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_event_scope_never_falls_back_to_history_or_epvpn(self):
        result = self.results("--scope", "40C3")
        self.assertEqual([claim["id"] for claim in result["claims"]], ["current"])
        self.assertFalse(result["selection"]["historical_fallback"])

    def test_generic_inclusion_does_not_smuggle_historical_records(self):
        result = self.results("--scope", "40C3", "--include-generic")
        self.assertEqual({claim["id"] for claim in result["claims"]}, {"current", "generic"})
        reasons = {claim["id"]: claim["selection_reason"] for claim in result["claims"]}
        self.assertEqual(reasons["generic"], "generic_evidence_explicitly_included")

    def test_history_is_available_when_explicitly_requested(self):
        result = self.results("--scope", "40C3", "--scope", "39C3")
        self.assertEqual({claim["id"] for claim in result["claims"]}, {"current", "historical", "mixed-history"})
        all_results = self.results("--all-scopes")
        self.assertEqual(len(all_results["claims"]), len(self.claims))

    def test_filters_preserve_source_urls_and_qualifications(self):
        result = self.results("--all-scopes", "--topic", "sip_core", "--kind", "published_plan", "--text", "current")
        self.assertEqual(result["matched_count"], 1)
        claim = result["claims"][0]
        self.assertEqual(claim["evidence_kind"], "published_plan")
        self.assertEqual(claim["qualification"], "Plan, not an observed result.")
        self.assertEqual(claim["sources"][0]["url"], "https://example.org/telephony")

    def test_missing_and_unknown_scopes_fail_instead_of_guessing(self):
        for args in ((), ("--scope", "999C3"), ("--include-generic",)):
            with self.subTest(args=args):
                result = self.run_query(*args)
                self.assertEqual(result.returncode, 2)

    def test_directory_remains_a_supported_alias(self):
        current = self.results("--scope", "EPVPN")
        legacy = self.results("--scope", "EPVPN", directory_option="--directory")
        self.assertEqual(current, legacy)

    def test_default_data_directory_is_independent_of_working_directory(self):
        result = subprocess.run(
            [sys.executable, str(QUERY), "--list-options", "--json"],
            cwd=self.directory, text=True, capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("40C3", json.loads(result.stdout)["scopes"])


class ProvenanceValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ccc-phone-validate-")
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name) / "data"
        shutil.copytree(ROOT / "data", self.directory)

    def run_audit(self):
        audit = VALIDATE.Audit(self.directory)
        VALIDATE.validate_exports(audit)
        return audit

    def change_graph(self, transform):
        path = self.directory / "knowledge_graph.jsonld"
        graph = read_json(path)
        transform(graph)
        write_json(path, graph)

    def test_repository_exports_have_consistent_provenance(self):
        self.assertEqual(self.run_audit().errors, [])

    def test_lost_claim_provenance_is_rejected(self):
        def remove_source(graph):
            node = next(n for n in graph["@graph"] if "Claim" in VALIDATE.types(n))
            node["sources"] = []
        self.change_graph(remove_source)
        self.assertTrue(any("source" in error for error in self.run_audit().errors))

    def test_scope_description_loss_is_rejected(self):
        def remove_scope(graph):
            node = next(n for n in graph["@graph"] if "Claim" in VALIDATE.types(n))
            node.pop("scopeDescription")
        self.change_graph(remove_scope)
        self.assertTrue(any("scopeDescription" in error for error in self.run_audit().errors))

    def test_changed_predicate_is_rejected(self):
        def replace_predicate(graph):
            node = next(n for n in graph["@graph"] if "Claim" in VALIDATE.types(n))
            node["predicate"] = "urn:ccc-telephony:predicate:unsupported-replacement"
        self.change_graph(replace_predicate)
        self.assertTrue(any("predicate IRI" in error for error in self.run_audit().errors))

    def test_changed_compatibility_result_is_rejected(self):
        def invert_result(graph):
            node = next(n for n in graph["@graph"] if "CommunityCompatibilityObservation" in VALIDATE.types(n))
            original = node["reportedFeatures"]["@value"]["registration"]
            node["reportedFeatures"]["@value"]["registration"] = "fail" if original == "pass" else "pass"
        self.change_graph(invert_result)
        self.assertTrue(any("reported features differ" in error for error in self.run_audit().errors))

    def test_changed_conflict_statement_is_rejected(self):
        def replace_statement(graph):
            node = next(n for n in graph["@graph"] if "SourceConflict" in VALIDATE.types(n))
            node["statements"]["@value"] = {"older": "An unsupported replacement statement"}
        self.change_graph(replace_statement)
        self.assertTrue(any("conflict statements differ" in error for error in self.run_audit().errors))

    def test_unknown_source_alias_is_rejected(self):
        path = self.directory / "source_aliases.json"
        aliases = read_json(path)
        alias = next(iter(aliases))
        aliases[alias] = "src-does-not-exist"
        write_json(path, aliases)
        self.assertTrue(any("unknown source" in error for error in self.run_audit().errors))

    def test_partial_source_date_cannot_be_mislabeled_as_a_day(self):
        def change_precision(graph):
            node = next(n for n in graph["@graph"] if "Source" in VALIDATE.types(n) and len(n.get("sourceDate", "")) in (4, 7))
            node["sourceDatePrecision"] = "day"
        self.change_graph(change_precision)
        self.assertTrue(any("date precision differs" in error for error in self.run_audit().errors))


class RequiredSchemaTests(unittest.TestCase):
    def test_required_schema_cannot_be_silently_skipped(self):
        with tempfile.TemporaryDirectory(prefix="ccc-phone-schema-") as name:
            audit = VALIDATE.Audit(Path(name) / "data")
            VALIDATE.validate_field_tests(audit, None, None, require_schema=True)
            self.assertTrue(any("schema is required" in error for error in audit.errors))

    def test_missing_jsonschema_is_an_error_when_schema_is_required(self):
        original_import = builtins.__import__

        def without_jsonschema(name, *args, **kwargs):
            if name == "jsonschema":
                raise ImportError("Simulated missing optional package")
            return original_import(name, *args, **kwargs)

        audit = VALIDATE.Audit(ROOT / "data")
        with mock.patch("builtins.__import__", side_effect=without_jsonschema):
            VALIDATE.validate_field_tests(audit, SCHEMA, [TEMPLATE], require_schema=True)
        self.assertTrue(any("jsonschema is unavailable" in error for error in audit.errors))


@unittest.skipIf(jsonschema is None, "Install requirements-dev.txt for schema checks; CI also uses --require-schema")
class FieldRecordGuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = read_json(SCHEMA)
        cls.template = read_json(TEMPLATE)
        validator_type = jsonschema.validators.validator_for(cls.schema)
        validator_type.check_schema(cls.schema)
        cls.validator = validator_type(cls.schema, format_checker=jsonschema.FormatChecker())

    def record_errors(self, record):
        return list(self.validator.iter_errors(record))

    def test_template_is_valid_and_records_no_successes(self):
        self.assertEqual(self.record_errors(self.template), [])
        self.assertTrue(all(result["status"] == "not_tested" for result in self.template["feature_outcomes"].values()))

    def test_template_cannot_claim_a_measured_outcome(self):
        record = copy.deepcopy(self.template)
        record["feature_outcomes"]["sip_registration"].update({
            "status": "passed", "observed_at": "2026-11-26T10:00:00Z", "repetitions": 1,
            "observed_behavior": "Observed in a fixture, not a real phone test.",
            "evidence_refs": ["ev-fixture"],
        })
        self.assertTrue(self.record_errors(record))

    def test_measured_result_requires_timestamp_and_evidence(self):
        record = copy.deepcopy(self.template)
        record["metadata"].update({"record_kind": "test_record", "record_id": "fixture-record"})
        for status in ("passed", "failed", "partial"):
            with self.subTest(status=status):
                record["feature_outcomes"]["sip_registration"]["status"] = status
                errors = self.record_errors(record)
                fields = {list(error.absolute_path)[-1] for error in errors if error.absolute_path}
                self.assertTrue({"observed_at", "repetitions", "evidence_refs"}.issubset(fields))

    def test_not_tested_cannot_include_observation_details(self):
        record = copy.deepcopy(self.template)
        record["feature_outcomes"]["sip_registration"]["observed_behavior"] = "This would falsely imply a test."
        self.assertTrue(self.record_errors(record))

    def make_record_repository(self, root):
        data = root / "data"
        data.mkdir()
        (root / "schemas").mkdir()
        (root / "templates").mkdir()
        observation_dir = root / "observations" / "40C3" / "handset"
        observation_dir.mkdir(parents=True)
        shutil.copyfile(SCHEMA, root / "schemas" / SCHEMA.name)
        template = root / "templates" / TEMPLATE.name
        shutil.copyfile(TEMPLATE, template)
        record = copy.deepcopy(self.template)
        record["metadata"].update({"record_kind": "test_record", "record_id": "fixture-observation"})
        record["feature_outcomes"]["sip_registration"]["status"] = "passed"
        write_json(observation_dir / "record.json", record)
        return data, template

    def test_default_validation_rejects_nested_observation_without_evidence(self):
        with tempfile.TemporaryDirectory(prefix="ccc-phone-observations-") as name:
            data, _ = self.make_record_repository(Path(name))
            audit = VALIDATE.Audit(data)
            VALIDATE.validate_field_tests(audit, None, None, require_schema=True)
        self.assertEqual(audit.counts["field_test_records_checked"], 2)
        self.assertTrue(any("observations/40C3/handset/record.json" in error for error in audit.errors))

    def test_explicit_records_do_not_add_default_observations(self):
        with tempfile.TemporaryDirectory(prefix="ccc-phone-observations-") as name:
            data, template = self.make_record_repository(Path(name))
            audit = VALIDATE.Audit(data)
            VALIDATE.validate_field_tests(audit, None, [template], require_schema=True)
        self.assertEqual(audit.counts["field_test_records_checked"], 1)
        self.assertEqual(audit.errors, [])

    def test_repo_schema_and_template_are_found_from_any_working_directory(self):
        with tempfile.TemporaryDirectory(prefix="ccc-phone-cwd-") as name:
            result = subprocess.run(
                [sys.executable, str(VALIDATOR), "--require-schema", "--json"],
                cwd=name, text=True, capture_output=True, check=False,
            )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report["valid"])
        self.assertGreaterEqual(report["counts"]["field_test_records_checked"], 1)


if __name__ == "__main__":
    unittest.main()
