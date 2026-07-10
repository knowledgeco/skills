from __future__ import annotations

import copy
import importlib.util
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools" / "validate_control_files.py"
SPEC = importlib.util.spec_from_file_location("validate_control_files", MODULE_PATH)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = validator
SPEC.loader.exec_module(validator)


class ControlFileValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schemas = validator.load_schemas()

    def result_for(self, path: Path, *, strict: bool = True):
        return validator.validate_path(path, self.schemas, strict=strict, explicit=True)

    def test_all_shipped_examples_validate(self) -> None:
        paths = validator.discover_files(ROOT / "examples")
        self.assertEqual(16, len(paths))
        failures = {
            str(path.relative_to(ROOT)): self.result_for(path).issues
            for path in paths
            if self.result_for(path).issues
        }
        self.assertEqual({}, failures)

    def test_valid_fixtures_validate(self) -> None:
        paths = validator.discover_files(ROOT / "tests" / "fixtures" / "valid")
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path=path.name):
                self.assertTrue(self.result_for(path).passed)

    def test_every_invalid_fixture_fails(self) -> None:
        paths = validator.discover_files(ROOT / "tests" / "fixtures" / "invalid")
        self.assertGreaterEqual(len(paths), 5)
        for path in paths:
            with self.subTest(path=path.name):
                result = self.result_for(path)
                self.assertTrue(result.issues, f"{path} unexpectedly passed")

    def test_declared_zone_patterns_fail_closed(self) -> None:
        result = self.result_for(ROOT / "tests" / "fixtures" / "invalid" / "invalid-zone-pattern.yaml")
        self.assertTrue(any("repository-root-relative" in issue.message for issue in result.issues))

    def test_overlapping_conflict_only_zones_are_rejected_without_target(self) -> None:
        result = self.result_for(ROOT / "tests" / "fixtures" / "invalid" / "overlapping-zone-conflict.yaml")
        self.assertTrue(any("overlap" in issue.message for issue in result.issues))

    def test_duplicate_zone_names_are_rejected(self) -> None:
        result = self.result_for(ROOT / "tests" / "fixtures" / "invalid" / "duplicate-zone-names.yaml")
        self.assertTrue(any("duplicate zone name" in issue.message for issue in result.issues))

    def test_child_contract_is_compared_with_resolved_parent(self) -> None:
        result = self.result_for(ROOT / "tests" / "fixtures" / "invalid" / "child-parent-mismatch.yaml")
        messages = "\n".join(issue.message for issue in result.issues)
        self.assertIn("does not equal resolved parent", messages)
        self.assertIn("local freedom may not overlap", messages)
        self.assertIn("completion unit", messages)

    def test_child_cannot_omit_parent_constraint_and_reintroduce_it_as_freedom(self) -> None:
        path = ROOT / "examples" / "execution" / "delegated-child-contract.yaml"
        data = validator.parse_control_file(path)
        del data["inherited_nonnegotiables"]["deviation.data_loss"]
        data["local_freedom"]["data_loss"] = "adaptive"
        schema = self.schemas[validator.SCHEMA_BY_KIND["delegated-child-contract"]]
        issues = validator.semantic_issues(data, schema, path)
        self.assertTrue(any("local freedom" in issue.message and "resolved parent" in issue.message for issue in issues))

    def test_profile_expansion_is_deterministic(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "execution" / "production.yaml")
        schema = self.schemas[validator.SCHEMA_BY_KIND["execution-envelope"]]
        context = {"path": "src/core/queue.py", "component": None, "workflow": None, "domain": None}
        first, first_issues = validator.resolve_execution_envelope(data, schema, context)
        second, second_issues = validator.resolve_execution_envelope(copy.deepcopy(data), schema, copy.deepcopy(context))
        self.assertEqual([], first_issues)
        self.assertEqual([], second_issues)
        self.assertEqual(first, second)
        self.assertEqual("exact", first["controls"]["fidelity"]["product_behavior"])

    def test_profile_examples_equal_bundled_defaults(self) -> None:
        schema = self.schemas[validator.SCHEMA_BY_KIND["execution-envelope"]]
        for profile, expected in schema["x-knowledgeco-profile-defaults"].items():
            with self.subTest(profile=profile):
                data = validator.parse_control_file(ROOT / "examples" / "execution" / f"{profile}.yaml")
                actual = {key: data[key] for key in (*validator.CONTROL_FAMILIES, "escalate_on")}
                self.assertEqual(expected, actual)

    def test_custom_profile_must_materialize_every_control_family(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "execution" / "production.yaml")
        schema = self.schemas[validator.SCHEMA_BY_KIND["execution-envelope"]]
        data["profile"] = "x-regulated-production"
        effective, issues = validator.resolve_execution_envelope(data, schema)
        self.assertEqual([], issues)
        self.assertEqual("x-regulated-production", effective["profile"])

        del data["evidence"]
        effective, issues = validator.resolve_execution_envelope(data, schema)
        self.assertEqual({}, effective)
        self.assertTrue(any("every control family" in issue.message for issue in issues))

    def test_custom_profile_must_materialize_every_portable_control(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "execution" / "production.yaml")
        schema = self.schemas[validator.SCHEMA_BY_KIND["execution-envelope"]]
        data["profile"] = "x-regulated-production"
        del data["fidelity"]["data_schema"]
        effective, issues = validator.resolve_execution_envelope(data, schema)
        self.assertEqual({}, effective)
        self.assertTrue(any("fidelity.data_schema" in issue.message for issue in issues))

    def test_pending_machine_root_overrides_merge_monotonically(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "execution" / "production.yaml")
        data["authority"] = {"origin": "machine", "status": "pending_operator"}
        data["autonomy"]["stop_at"] = "completion"
        data["evidence"]["bug_fix"] = "proposed"
        data["escalate_on"] = ["artifact_mismatch"]
        schema = self.schemas[validator.SCHEMA_BY_KIND["execution-envelope"]]
        effective, issues = validator.resolve_execution_envelope(data, schema)
        self.assertTrue(any("incomparable" in issue.message or "may not loosen" in issue.message for issue in issues))
        self.assertEqual("escalation", effective["controls"]["autonomy"]["stop_at"])
        self.assertEqual(
            ["failing_test_then_passing_test", "proposed"],
            effective["controls"]["evidence"]["bug_fix"],
        )
        self.assertIn("acceptance_criterion_failure", effective["controls"]["escalate_on"])
        self.assertIn("artifact_mismatch", effective["controls"]["escalate_on"])

    def test_zone_resolution_applies_all_match_dimensions(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "execution" / "zoned-example.yaml")
        schema = self.schemas[validator.SCHEMA_BY_KIND["execution-envelope"]]
        effective, issues = validator.resolve_execution_envelope(
            data,
            schema,
            {"path": "src/public-api/client.py", "component": "api", "workflow": None, "domain": None},
        )
        self.assertEqual([], issues)
        self.assertEqual(["public-api-symbols"], effective["applied_zones"])
        self.assertEqual("locked", effective["controls"]["fidelity"]["public_api"])
        self.assertEqual("one_symbol", effective["controls"]["granularity"]["execution_batch"])
        public_api_provenance = effective["provenance"]["fidelity.public_api"]
        self.assertEqual("locked", public_api_provenance["effective"])
        self.assertEqual(
            ["profile:prototype", "root:repository", "zone:public-api-symbols"],
            [entry["source"] for entry in public_api_provenance["sources"]],
        )

    def test_path_globs_are_anchored_and_segment_local(self) -> None:
        self.assertTrue(validator._pattern_match("src/client.py", "src/*.py"))
        self.assertFalse(validator._pattern_match("src/nested/client.py", "src/*.py"))
        self.assertTrue(validator._pattern_match("src/client.py", "src/**/client.py"))
        self.assertTrue(validator._pattern_match("src/nested/client.py", "src/**/client.py"))
        self.assertFalse(validator._pattern_match("other/src/client.py", "src/**"))
        self.assertTrue(validator._pattern_match("src/file[1].py", "src/file[1].py"))

    def test_effective_resolution_rejects_unsafe_context_paths(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "execution" / "zoned-example.yaml")
        schema = self.schemas[validator.SCHEMA_BY_KIND["execution-envelope"]]
        effective, issues = validator.resolve_execution_envelope(
            data,
            schema,
            {"path": "/absolute/path.py", "component": None, "workflow": None, "domain": None},
        )
        self.assertEqual({}, effective)
        self.assertTrue(any("repository-root-relative" in issue.message for issue in issues))

    def test_custom_match_dimension_fails_closed_without_matcher(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "execution" / "zoned-example.yaml")
        data["zones"].append(
            {
                "name": "team-owned",
                "match": {"x-team": "platform"},
                "fidelity": {"product_behavior": "exact"},
            }
        )
        schema = self.schemas[validator.SCHEMA_BY_KIND["execution-envelope"]]
        effective, issues = validator.resolve_execution_envelope(
            data,
            schema,
            {"path": "src/client.py", "component": None, "workflow": None, "domain": None},
        )
        self.assertTrue(effective)
        self.assertTrue(any("unsupported match dimension" in issue.message for issue in issues))

    def test_conflicting_custom_zone_values_are_rejected(self) -> None:
        result = self.result_for(ROOT / "tests" / "fixtures" / "invalid" / "conflicting-zones.yaml")
        messages = "\n".join(issue.message for issue in result.issues)
        self.assertIn("zones conflict with zones[0]", messages)

    def test_child_contract_cannot_loosen_inherited_fidelity(self) -> None:
        result = self.result_for(ROOT / "tests" / "fixtures" / "invalid" / "child-loosens.yaml")
        messages = "\n".join(issue.message for issue in result.issues)
        self.assertIn("loosens inherited", messages)

    def test_child_contract_must_carry_complete_parent_and_escalations(self) -> None:
        path = ROOT / "examples" / "execution" / "delegated-child-contract.yaml"
        data = validator.parse_control_file(path)
        data["inherited_nonnegotiables"].pop("fidelity.data_schema", None)
        data["escalate_on"] = ["x-ignore-parent-escalations"]
        data["work_limit"]["scope"] = "repository"
        schema = self.schemas[validator.SCHEMA_BY_KIND["delegated-child-contract"]]
        issues = validator.semantic_issues(data, schema, path)
        messages = "\n".join(issue.message for issue in issues)
        self.assertIn("missing resolved parent constraint 'fidelity.data_schema'", messages)
        self.assertIn("missing parent escalation", messages)
        self.assertIn("broader than parent granularity.diff_scope", messages)

    def test_child_file_boundaries_are_machine_verifiable(self) -> None:
        path = ROOT / "examples" / "execution" / "delegated-child-contract.yaml"
        data = validator.parse_control_file(path)
        data["work_limit"]["files"] = "entire repository including migrations and public API"
        data["work_limit"]["max_files"] = 9999
        schema = self.schemas[validator.SCHEMA_BY_KIND["delegated-child-contract"]]
        issues = validator.schema_issues(data, schema) + validator.semantic_issues(data, schema, path)
        self.assertTrue(any("files" in issue.path or "file" in issue.message for issue in issues))

        data = validator.parse_control_file(path)
        data["work_limit"]["files"] = ["**/**"]
        issues = validator.semantic_issues(data, schema, path)
        self.assertTrue(any("repository-wide pattern" in issue.message for issue in issues))

        data = validator.parse_control_file(path)
        data["work_limit"]["files"] = ["./**/**"]
        issues = validator.semantic_issues(data, schema, path)
        self.assertTrue(any("repository-wide pattern" in issue.message for issue in issues))

        data = validator.parse_control_file(path)
        data["work_limit"]["scope"] = "one_file"
        data["work_limit"]["files"] = ["src/**"]
        issues = validator.semantic_issues(data, schema, path)
        self.assertTrue(any("exactly one non-glob file" in issue.message for issue in issues))

    def test_unknown_fidelity_requires_documented_extension_prefix(self) -> None:
        invalid = self.result_for(ROOT / "tests" / "fixtures" / "invalid" / "unknown-fidelity.yaml")
        self.assertTrue(invalid.issues)

        data = validator.parse_control_file(ROOT / "examples" / "execution" / "production.yaml")
        data["fidelity"]["product_behavior"] = "x-regulated-compatible"
        schema = self.schemas[validator.SCHEMA_BY_KIND["execution-envelope"]]
        self.assertEqual([], validator.schema_issues(data, schema))

    def test_machine_cannot_fill_operator_decision(self) -> None:
        result = self.result_for(ROOT / "tests" / "fixtures" / "invalid" / "fabricated-operator-decision.yaml")
        self.assertTrue(any(issue.source == "schema" for issue in result.issues))

    def test_surface_audit_evidence_classes_are_closed(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "surface-audit-example.yaml")
        data["checks"][0]["evidence"][0]["class"] = "looks-good"
        schema = self.schemas[validator.SCHEMA_BY_KIND["surface-audit"]]
        issues = validator.schema_issues(data, schema)
        self.assertTrue(any("looks-good" in issue.message for issue in issues))

    def test_surface_audit_rejects_status_grade_and_evidence_contradictions(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "surface-audit-example.yaml")
        data["checks"][0]["finding"]["status"] = "no-finding"
        data["checks"][0]["finding"]["grade"] = "blocker"
        schema = self.schemas[validator.SCHEMA_BY_KIND["surface-audit"]]
        self.assertTrue(validator.schema_issues(data, schema) or validator.audit_semantic_issues(data))

        data = validator.parse_control_file(ROOT / "examples" / "surface" / "surface-audit-example.yaml")
        check = data["checks"][2]
        check["finding"]["grade"] = "pass"
        check["evidence"] = [
            {
                "class": "suspected-convergence",
                "source": "model-impression",
                "observation": "The surface may be generic."
            }
        ]
        self.assertTrue(validator.schema_issues(data, schema) or validator.audit_semantic_issues(data))

    def test_surface_audit_requires_unique_checks_and_withdrawal_counterevidence(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "surface-audit-example.yaml")
        data["checks"][1]["counterevidence"] = []
        data["checks"].append(copy.deepcopy(data["checks"][0]))
        issues = validator.audit_semantic_issues(data)
        messages = "\n".join(issue.message for issue in issues)
        self.assertIn("withdrawn finding requires counterevidence", messages)
        self.assertIn("duplicates $.checks[0].id", messages)

        data = validator.parse_control_file(ROOT / "examples" / "surface" / "surface-audit-example.yaml")
        data["checks"][1]["counterevidence"] = [""]
        schema = self.schemas[validator.SCHEMA_BY_KIND["surface-audit"]]
        self.assertTrue(validator.schema_issues(data, schema) or validator.audit_semantic_issues(data))

    def test_surface_audit_witness_claims_are_compatible(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "surface-audit-example.yaml")
        schema = self.schemas[validator.SCHEMA_BY_KIND["surface-audit"]]
        data["witness"]["independence"] = "different-instrument"
        data["witness"]["maker_relation"] = "same-maker-different-method"
        issues = validator.audit_semantic_issues(data)
        self.assertTrue(any("incompatible" in issue.message for issue in issues))

        data["witness"]["maker_relation"] = "same-maker"
        data["witness"]["independence"] = "x-different-instrument"
        self.assertTrue(validator.schema_issues(data, schema) or validator.audit_semantic_issues(data))

    def test_visual_and_interaction_checks_require_their_claimed_instrument(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "surface-audit-example.yaml")
        data["checks"][0]["evidence"] = [
            {
                "class": "implementation-trace",
                "source": "component/layout",
                "observation": "The source declares a persistent rail."
            }
        ]
        issues = validator.audit_semantic_issues(data)
        self.assertTrue(any("rendered-artifact" in issue.message for issue in issues))

        data = validator.parse_control_file(ROOT / "examples" / "surface" / "surface-audit-example.yaml")
        data["checks"][2]["evidence"] = [
            {
                "class": "rendered-artifact",
                "source": "capture/mobile-offline.png",
                "observation": "The recovery action is visible."
            }
        ]
        issues = validator.audit_semantic_issues(data)
        self.assertTrue(any("interaction-execution" in issue.message for issue in issues))

    def test_generic_release_profile_cannot_publish(self) -> None:
        schema = self.schemas[validator.SCHEMA_BY_KIND["execution-envelope"]]
        release = schema["x-knowledgeco-profile-defaults"]["release"]
        self.assertEqual("prohibited", release["autonomy"]["publication"])

    def test_state_completion_requires_implemented_passed_required_states(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "state-manifest-example.yaml")
        data["completion"] = {"status": "complete", "blocking_state_ids": []}
        issues = validator.state_semantic_issues(data)
        messages = "\n".join(issue.message for issue in issues)
        self.assertIn("must be implemented", messages)

    def test_state_completion_requires_every_bound_check_to_pass(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "state-manifest-example.yaml")
        data["completion"] = {"status": "complete", "blocking_state_ids": []}
        for state in data["states"]:
            if state.get("applicability") != "required":
                continue
            state["implementation"]["status"] = "implemented"
            binding = state["test_bindings"][0]
            state["evidence"] = [
                {
                    "class": "code_trace",
                    "ref": "src/unrelated.py",
                    "result": "passed",
                    "observed": "An unrelated implementation path exists.",
                },
                {
                    "class": binding["kind"].replace("visual_fixture", "visual_regression"),
                    "ref": binding["ref"],
                    "result": "failed",
                    "observed": "The bound check failed.",
                },
            ]
        issues = validator.state_semantic_issues(data)
        messages = "\n".join(issue.message for issue in issues)
        self.assertIn("required evidence must pass", messages)
        self.assertIn("test binding", messages)

    def test_state_blockers_must_resolve(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "state-manifest-example.yaml")
        data["completion"]["blocking_state_ids"].append("missing-state")
        issues = validator.state_semantic_issues(data)
        self.assertTrue(any("does not resolve" in issue.message for issue in issues))

    def test_genealogy_ids_are_unique(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "genealogy-example.yaml")
        data["exceptions"].append(copy.deepcopy(data["exceptions"][0]))
        issues = validator.genealogy_semantic_issues(data)
        self.assertTrue(any("duplicates" in issue.message for issue in issues))

    def test_genealogy_nested_ids_are_unique_within_component(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "genealogy-example.yaml")
        component = data["components"][0]
        component["rejected_options"].append(copy.deepcopy(component["rejected_options"][0]))
        component["lineage"].append(copy.deepcopy(component["lineage"][0]))
        issues = validator.genealogy_semantic_issues(data)
        messages = "\n".join(issue.message for issue in issues)
        self.assertIn("rejected_options", messages)
        self.assertIn("lineage", messages)

    def test_voice_terms_cannot_fork_by_display_name(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "voice-constitution-example.yaml")
        duplicate = copy.deepcopy(data["terms"][0])
        duplicate["preferred"] = "field_record_duplicate"
        duplicate["display"] = duplicate["display"].lower()
        data["terms"].append(duplicate)
        issues = validator.voice_semantic_issues(data)
        self.assertTrue(any("ignoring case" in issue.message for issue in issues))

    def test_protected_language_and_canonical_term_mechanics_cannot_conflict(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "voice-constitution-example.yaml")
        term = data["terms"][0]
        term["display"] = "field record"
        term["capitalization"] = "sentence case"
        term["plural"] = "field records"
        term["migration"] = "Replace Field Record with observation."
        issues = validator.voice_semantic_issues(data)
        messages = "\n".join(issue.message for issue in issues)
        self.assertIn("protected exact language", messages)
        self.assertIn("capitalization", messages)
        self.assertIn("plural", messages)
        self.assertIn("migration", messages)

        data = validator.parse_control_file(ROOT / "examples" / "surface" / "voice-constitution-example.yaml")
        data["terms"][0]["display"] = "Observation"
        issues = validator.voice_semantic_issues(data)
        self.assertTrue(any("protected exact language" in issue.message for issue in issues))

    def test_surface_decision_ids_and_option_references_are_valid(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "field-tool.yaml")
        decision = data["operator_decisions"][0]
        duplicate = copy.deepcopy(decision)
        duplicate["options"].append(copy.deepcopy(duplicate["options"][0]))
        duplicate["machine_recommendation"]["option_id"] = "missing-option"
        duplicate["status"] = "decided"
        duplicate["operator_choice"] = "another-missing-option"
        duplicate["decided_by"] = "operator"
        data["operator_decisions"].append(duplicate)
        issues = validator.surface_constitution_semantic_issues(data)
        messages = "\n".join(issue.message for issue in issues)
        self.assertIn("duplicates $.operator_decisions[0].id", messages)
        self.assertIn("duplicate option id", messages)
        self.assertIn("machine recommendation does not resolve", messages)
        self.assertIn("operator choice does not resolve", messages)

    def test_surface_audit_example_accounts_for_every_convergence_test(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "surface-audit-example.yaml")
        expected = {
            "logo-swap",
            "monochrome",
            "thumbnail",
            "component-library-residue",
            "mobile-mutation",
            "copy-substitution",
            "state",
            "exception",
            "distinctiveness-budget",
        }
        self.assertEqual(expected, {check["test"] for check in data["checks"]})

    def test_every_audit_accounts_for_each_builtin_test_once(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "surface-audit-example.yaml")
        data["checks"] = [check for check in data["checks"] if check["test"] != "monochrome"]
        issues = validator.audit_semantic_issues(data)
        self.assertTrue(any("missing built-in convergence test 'monochrome'" in issue.message for issue in issues))

        data = validator.parse_control_file(ROOT / "examples" / "surface" / "surface-audit-example.yaml")
        monochrome = next(check for check in data["checks"] if check["test"] == "monochrome")
        monochrome["test"] = "thumbnail"
        issues = validator.audit_semantic_issues(data)
        messages = "\n".join(issue.message for issue in issues)
        self.assertIn("duplicate built-in convergence test 'thumbnail'", messages)
        self.assertIn("missing built-in convergence test 'monochrome'", messages)

    def test_audit_can_record_an_inapplicable_builtin_test(self) -> None:
        data = validator.parse_control_file(ROOT / "examples" / "surface" / "surface-audit-example.yaml")
        check = next(check for check in data["checks"] if check["test"] == "exception")
        check["evidence"] = [
            {
                "class": "not-applicable",
                "source": "constitution-and-genealogy",
                "observation": "This surface declares no intentional exceptions in the audited scope.",
            }
        ]
        check["finding"] = {
            "status": "not-applicable",
            "grade": "not-applicable",
            "statement": "The exception test does not apply because the audited scope declares no exceptions.",
        }
        schema = self.schemas[validator.SCHEMA_BY_KIND["surface-audit"]]
        self.assertEqual([], validator.schema_issues(data, schema))
        self.assertEqual([], validator.audit_semantic_issues(data))

        check["finding"] = {
            "status": "confirmed",
            "grade": "finding",
            "statement": "A substantive finding cannot be supported by omission evidence.",
        }
        issues = validator.audit_semantic_issues(data)
        self.assertTrue(any("not-applicable evidence requires" in issue.message for issue in issues))
        check["finding"] = {
            "status": "not-applicable",
            "grade": "not-applicable",
            "statement": "The exception test does not apply because the audited scope declares no exceptions.",
        }

        check["decision_route"] = "machine-action"
        check["remediation"] = "Add an exception."
        check["human_verdict"] = {
            "status": "pending",
            "question": "Should this irrelevant test be acted on?",
        }
        issues = validator.audit_semantic_issues(data)
        messages = "\n".join(issue.message for issue in issues)
        self.assertIn("decision_route: not-applicable", messages)
        self.assertIn("remediation: null", messages)
        self.assertIn("human_verdict: null", messages)


if __name__ == "__main__":
    unittest.main()
