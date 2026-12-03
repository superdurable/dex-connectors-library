# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Guard required provider scenarios for every Python and TypeScript connector package."""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from script import connector_conformance



class MutationSelfTestSelectionTest(unittest.TestCase):
    """Select only connectors whose conformance-relevant inputs changed."""

    def select(self, paths: list[str], behavior_changed_manifests: set[str] = frozenset()) -> tuple[list[str], list]:
        with tempfile.TemporaryDirectory() as directory, patch.object(connector_conformance, "ROOT", Path(directory)), \
                patch.object(connector_conformance.subprocess, "check_output") as check_output:
            root = Path(directory)
            for name in ("alpha", "beta", "gamma"):
                (root / "connectors" / name / "go").mkdir(parents=True)
                (root / "connectors" / name / "connector.yaml").write_text("metadata: {}\n")
                (root / "conformance/connectors" / name).mkdir(parents=True)
                (root / "conformance/connectors" / name / "scenarios.json").write_text("{}")
            check_output.side_effect = lambda command, **_: json.dumps(
                {path: path in behavior_changed_manifests for path in command[6:]})
            selected = connector_conformance.mutation_self_test_connectors(paths, "base-sha", "HEAD")
            return [str(connector.relative_to(root)) for connector in selected], check_output.call_args_list

    def test_display_metadata_only_manifest_change_selects_nothing(self) -> None:
        selected, calls = self.select(["connectors/alpha/connector.yaml", "connectors/beta/connector.yaml",
                                       "connectors/alpha/README.md", "connectors/beta/logo.svg",
                                       "connectors/beta/ui/index.html", "site/src/App.tsx"])
        self.assertEqual([], selected)
        self.assertEqual(1, len(calls))
        self.assertEqual(["go", "run", "./cmd/connectorctl", "conformance-manifest-changes", "base-sha", "HEAD",
                          "connectors/alpha/connector.yaml", "connectors/beta/connector.yaml"], calls[0].args[0])

    def test_behavior_affecting_manifest_change_selects_connector(self) -> None:
        selected, _ = self.select(["connectors/alpha/connector.yaml", "connectors/beta/connector.yaml"],
                                  {"connectors/beta/connector.yaml"})
        self.assertEqual(["connectors/beta"], selected)

    def test_nested_ui_directory_in_package_selects_connector(self) -> None:
        selected, calls = self.select(["connectors/alpha/go/ui/x.go"])
        self.assertEqual(["connectors/alpha"], selected)
        self.assertEqual([], calls)

    def test_fixture_change_selects_connector(self) -> None:
        selected, calls = self.select(["conformance/connectors/gamma/scenarios.json"])
        self.assertEqual(["connectors/gamma"], selected)
        self.assertEqual([], calls)

    def test_package_source_change_selects_connector_without_manifest_comparison(self) -> None:
        selected, calls = self.select(["connectors/alpha/python/src/client.py", "connectors/beta/go/client.go",
                                       "connectors/gamma/typescript/test/conformance.test.ts",
                                       "connectors/alpha/connector.yaml"])
        self.assertEqual(["connectors/alpha", "connectors/beta", "connectors/gamma"], selected)
        self.assertEqual([], calls)

    def test_shared_runner_change_selects_every_fixture(self) -> None:
        for shared_path in ("script/connector_conformance.py", "conformance/runners/python/runner.py",
                            "cmd/connectorctl/conformance_operations.go",
                            "cmd/connectorctl/conformance_manifest_changes.go"):
            with self.subTest(path=shared_path):
                selected, calls = self.select([shared_path, "connectors/alpha/connector.yaml"])
                self.assertEqual(["connectors/alpha", "connectors/beta", "connectors/gamma"], selected)
                self.assertEqual([], calls)

    def test_sdk_change_keeps_existing_selection(self) -> None:
        paths = ["sdkpython/src/dex_connector_sdk/conformance.py", "sdkts/src/index.ts", "sdkgo/step.go",
                 "cmd/connectorctl/main_test.go"]
        with patch.object(connector_conformance, "operation_discovery_changed_connectors") as compare:
            selected, calls = self.select(paths)
        self.assertEqual([], selected)
        self.assertEqual([], calls)
        compare.assert_not_called()

    def test_operation_discovery_input_classification(self) -> None:
        for path in ("schema/manifest.go", "cmd/connectorctl/main.go", "cmd/connectorctl/python_codegen.py",
                     "internal/codegen/gomodel/model.go", "go.mod", "go.sum"):
            with self.subTest(path=path):
                self.assertTrue(connector_conformance.is_operation_discovery_input(path))
        for path in ("schema/manifest_test.go", "cmd/connectorctl/main_test.go",
                     "cmd/connectorctl/testdata/conformance_alias/connector.yaml", "sdkgo/go.mod",
                     "connectors/alpha/go/go.sum", "cmd/other/main.go", "docs/x.md"):
            with self.subTest(path=path):
                self.assertFalse(connector_conformance.is_operation_discovery_input(path))

    def test_discovery_change_adds_connectors_whose_operations_differ(self) -> None:
        with patch.object(connector_conformance, "operation_discovery_changed_connectors",
                          side_effect=lambda base, head, connectors: [connectors[1]]) as compare:
            selected, calls = self.select(["schema/manifest.go", "conformance/connectors/gamma/scenarios.json"])
        self.assertEqual(["connectors/beta", "connectors/gamma"], selected)
        self.assertEqual([], calls)
        base, head, connectors = compare.call_args.args
        self.assertEqual(("base-sha", "HEAD"), (base, head))
        self.assertEqual(["alpha", "beta", "gamma"], [connector.name for connector in connectors])


class MutationPortScopeTest(unittest.TestCase):
    """Mutate scenarios that every port replays, and skip a port only for an operation it does not implement."""

    implemented = {"python": {"getItem"}, "typescript": {"getItem", "listItems"}}

    def test_scenarios_every_port_replays_come_first_in_fixture_order(self) -> None:
        scenarios = [{"name": "search", "operation": "searchItems"}, {"name": "list", "operation": "listItems"},
                     {"name": "get-1", "operation": "getItem"}, {"name": "get-2", "operation": "getItem"}]
        ordered = connector_conformance.scenarios_every_port_replays_first(scenarios, self.implemented)
        self.assertEqual(["get-1", "get-2", "search", "list"], [item["name"] for item in ordered])

    def test_go_only_connector_keeps_fixture_order(self) -> None:
        scenarios = [{"name": "search", "operation": "searchItems"}, {"name": "get", "operation": "getItem"}]
        self.assertEqual(scenarios, connector_conformance.scenarios_every_port_replays_first(scenarios, {}))

    def test_ports_replay_only_implemented_operations(self) -> None:
        self.assertTrue(connector_conformance.does_language_replay("go", "searchItems", self.implemented))
        self.assertTrue(connector_conformance.does_language_replay("python", "getItem", self.implemented))
        self.assertFalse(connector_conformance.does_language_replay("python", "listItems", self.implemented))
        self.assertTrue(connector_conformance.does_language_replay("typescript", "listItems", self.implemented))
        self.assertFalse(connector_conformance.does_language_replay("typescript", "searchItems", self.implemented))


class OperationDiscoveryComparisonTest(unittest.TestCase):
    """Compare base and head connectorctl conformance-operations output over fixture connectors."""

    def compare(self, outputs: dict[tuple[str, str], object]) -> list[str]:
        def run(connectorctl: Path, manifest: str) -> str:
            output = outputs[(connectorctl.name, Path(manifest).parent.name)]
            if isinstance(output, Exception):
                raise output
            return output

        root = connector_conformance.ROOT
        with patch.object(connector_conformance, "build_connectorctl_at_revision",
                          side_effect=lambda revision, directory: Path(revision)), \
                patch.object(connector_conformance, "conformance_operations_output", side_effect=run), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            selected = connector_conformance.operation_discovery_changed_connectors(
                "base", "head", [root / "connectors/alpha", root / "connectors/beta"])
        return [connector.name for connector in selected]

    def test_identical_output_selects_nothing(self) -> None:
        same = '{"read":{"kind":"query","branches":["read"],"optionalInputFields":[]}}\n'
        self.assertEqual([], self.compare({(binary, name): same for binary in ("base", "head")
                                           for name in ("alpha", "beta")}))

    def test_differing_output_selects_connector(self) -> None:
        same = '{"read":{"kind":"query","branches":["read"],"optionalInputFields":["limit"]}}\n'
        dropped = '{"read":{"kind":"query","branches":["read"],"optionalInputFields":[]}}\n'
        self.assertEqual(["beta"], self.compare({("base", "alpha"): same, ("head", "alpha"): same,
                                                 ("base", "beta"): same, ("head", "beta"): dropped}))

    def test_head_failure_raises(self) -> None:
        with self.assertRaises(subprocess.CalledProcessError):
            self.compare({("base", "alpha"): "{}\n", ("head", "alpha"): "{}\n", ("base", "beta"): "{}\n",
                          ("head", "beta"): subprocess.CalledProcessError(1, ["connectorctl"])})

    def test_base_failure_selects_connector(self) -> None:
        self.assertEqual(["alpha"], self.compare({
            ("base", "alpha"): subprocess.CalledProcessError(1, ["connectorctl"]), ("head", "alpha"): "{}\n",
            ("base", "beta"): "{}\n", ("head", "beta"): "{}\n"}))

    def test_source_directories_cover_every_connectorctl_root_module_package(self) -> None:
        root = connector_conformance.ROOT
        listing = subprocess.check_output(
            ["go", "list", "-deps", "-f",
             '{{if .Module}}{{if .Module.Main}}{{.Dir}}{{range .EmbedFiles}}|{{.}}{{end}}{{"\\n"}}{{end}}{{end}}',
             "./cmd/connectorctl"],
            cwd=root, env={**os.environ, "GOWORK": "off"}, text=True)
        source_files = []
        for line in listing.splitlines():
            package_directory, *embed_files = line.split("|")
            relative = Path(package_directory).relative_to(root)
            source_files.append((relative / "source.go").as_posix())
            source_files.extend((relative / embed_file).as_posix() for embed_file in embed_files)
        self.assertIn("cmd/connectorctl/source.go", source_files)
        for path in source_files:
            with self.subTest(path=path):
                self.assertTrue(connector_conformance.is_operation_discovery_input(path))

    def test_build_archives_the_discovery_source_directories(self) -> None:
        self.assertEqual(("go.mod", "go.sum", *connector_conformance.OPERATION_DISCOVERY_SOURCE_DIRECTORIES),
                         connector_conformance.operation_discovery_archive_paths())
        with patch.object(connector_conformance.subprocess, "run") as run, \
                tempfile.TemporaryDirectory() as directory:
            connector_conformance.build_connectorctl_at_revision("base-sha", Path(directory) / "base")
        self.assertEqual(["git", "archive", "base-sha", *connector_conformance.operation_discovery_archive_paths()],
                         run.call_args_list[0].args[0])

    def test_build_failure_raises(self) -> None:
        with patch.object(connector_conformance.subprocess, "run",
                          side_effect=subprocess.CalledProcessError(128, ["git"])), \
                tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(subprocess.CalledProcessError):
                connector_conformance.build_connectorctl_at_revision("missing", Path(directory) / "base")


class NativeWireExemptionTest(unittest.TestCase):
    def test_reviewed_native_connectors_are_exempt_without_fixtures(self) -> None:
        exemptions = connector_conformance.conformance_exemptions()
        listed = json.loads((connector_conformance.ROOT / "conformance/exemptions.yaml").read_text())["exemptions"]
        self.assertEqual({entry["connector"] for entry in listed}, connector_conformance.NATIVE_WIRE_CONNECTORS)
        self.assertEqual(set(exemptions), {
            connector for connector in connector_conformance.NATIVE_WIRE_CONNECTORS
            if (connector_conformance.ROOT / connector / "connector.yaml").is_file()})
        for connector_path, reason in exemptions.items():
            with self.subTest(connector=connector_path), patch.object(connector_conformance.subprocess, "run") as run:
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    connector_conformance.run_connector(
                        connector_conformance.ROOT / connector_path,
                        [connector_path + "/python/client.py"], exemptions)
                self.assertIn(f"exempt ({reason})", output.getvalue())
                run.assert_not_called()

    def test_http_connector_cannot_be_exempt(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch.object(connector_conformance, "ROOT", Path(directory)):
            root = Path(directory)
            (root / "connectors/stripe").mkdir(parents=True)
            (root / "connectors/stripe/connector.yaml").write_text("metadata: stripe\n")
            exemption_file = root / "conformance/exemptions.yaml"
            exemption_file.parent.mkdir()
            exemption_file.write_text(json.dumps({"schemaVersion": 1, "exemptions": [
                {"connector": "connectors/stripe", "reason": "convenient"}]}))
            with self.assertRaisesRegex(ValueError, "not an approved native-wire connector"):
                connector_conformance.conformance_exemptions()

    def test_exemption_of_absent_connector_is_skipped_until_it_lands(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch.object(connector_conformance, "ROOT", Path(directory)):
            root = Path(directory)
            (root / "connectors/mysql/python").mkdir(parents=True)
            (root / "connectors/mysql/connector.yaml").write_text("metadata: mysql\n")
            (root / "connectors/mysql/python/pyproject.toml").write_text("[project]\n")
            exemption_file = root / "conformance/exemptions.yaml"
            exemption_file.parent.mkdir()
            exemption_file.write_text(json.dumps({"schemaVersion": 1, "exemptions": [
                {"connector": "connectors/mysql", "reason": "wire"},
                {"connector": "connectors/mongodb", "reason": "wire"}]}))
            self.assertEqual({"connectors/mysql": "wire"}, connector_conformance.conformance_exemptions())
            self.assertEqual(["connectors/mysql"],
                             [entry["connector"] for entry in connector_conformance.database_ci_matrix([])])

    def test_present_directory_without_manifest_cannot_be_exempt(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch.object(connector_conformance, "ROOT", Path(directory)):
            root = Path(directory)
            (root / "connectors/mongodb").mkdir(parents=True)
            exemption_file = root / "conformance/exemptions.yaml"
            exemption_file.parent.mkdir()
            exemption_file.write_text(json.dumps({"schemaVersion": 1, "exemptions": [
                {"connector": "connectors/mongodb", "reason": "wire"}]}))
            with self.assertRaisesRegex(ValueError, "is not a connector"):
                connector_conformance.conformance_exemptions()

    def test_absent_duplicate_exemption_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch.object(connector_conformance, "ROOT", Path(directory)):
            exemption_file = Path(directory) / "conformance/exemptions.yaml"
            exemption_file.parent.mkdir()
            exemption_file.write_text(json.dumps({"schemaVersion": 1, "exemptions": [
                {"connector": "connectors/mongodb", "reason": "wire"}] * 2}))
            with self.assertRaisesRegex(ValueError, "repeats"):
                connector_conformance.conformance_exemptions()

    def test_duplicate_and_empty_reasons_are_rejected(self) -> None:
        for entries, error in [
            ([{"connector": "connectors/mysql", "reason": ""}], "no exemption reason"),
            ([{"connector": "connectors/mysql", "reason": "wire"}] * 2, "repeats"),
        ]:
            with self.subTest(error=error), tempfile.TemporaryDirectory() as directory, patch.object(
                connector_conformance, "ROOT", Path(directory)
            ):
                root = Path(directory)
                (root / "connectors/mysql").mkdir(parents=True)
                (root / "connectors/mysql/connector.yaml").write_text("metadata: mysql\n")
                exemption_file = root / "conformance/exemptions.yaml"
                exemption_file.parent.mkdir()
                exemption_file.write_text(json.dumps({"schemaVersion": 1, "exemptions": entries}))
                with self.assertRaisesRegex(ValueError, error):
                    connector_conformance.conformance_exemptions()

    def test_ci_matrix_selects_only_changed_exempt_packages(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch.object(connector_conformance, "ROOT", Path(directory)), patch.object(
            connector_conformance, "conformance_exemptions", return_value={
                "connectors/postgresql": "wire", "connectors/mysql": "wire"}
        ):
            root = Path(directory)
            postgres = root / "connectors/postgresql/python"
            mysql = root / "connectors/mysql/typescript"
            postgres.mkdir(parents=True)
            mysql.mkdir(parents=True)
            (postgres / "pyproject.toml").write_text("[project]\n")
            (mysql / "package.json").write_text("{}")
            matrix = connector_conformance.database_ci_matrix(["connectors/postgresql/python/src/client.py"])
            self.assertEqual(matrix, [{"connector": "connectors/postgresql", "image": "postgres:17", "port": "5432"}])
            shared = connector_conformance.database_ci_matrix(["conformance/exemptions.yaml"])
            self.assertEqual({item["connector"] for item in shared},
                             {"connectors/postgresql", "connectors/mysql"})

    def test_database_ci_matrix_ignores_email_package(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch.object(connector_conformance, "ROOT", Path(directory)), patch.object(
            connector_conformance, "conformance_exemptions", return_value={"connectors/superdurable/email": "wire"}
        ):
            package = Path(directory) / "connectors/superdurable/email/python"
            package.mkdir(parents=True)
            (package / "pyproject.toml").write_text("[project]\n")
            self.assertEqual(connector_conformance.database_ci_matrix(["conformance/exemptions.yaml"]), [])

    def test_email_ci_matrix_selects_only_changed_exempt_packages(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch.object(connector_conformance, "ROOT", Path(directory)), patch.object(
            connector_conformance, "conformance_exemptions", return_value={"connectors/superdurable/email": "wire"}
        ):
            root = Path(directory)
            package = root / "connectors/superdurable/email/python"
            package.mkdir(parents=True)
            (package / "pyproject.toml").write_text("[project]\n")
            self.assertEqual(connector_conformance.email_ci_matrix(["connectors/mysql/go/client.go"]), [])
            expected = [{"connector": "connectors/superdurable/email"}]
            self.assertEqual(connector_conformance.email_ci_matrix(["connectors/superdurable/email/python/src/client.py"]), expected)
            self.assertEqual(connector_conformance.email_ci_matrix(["conformance/exemptions.yaml"]), expected)
            (package / "pyproject.toml").unlink()
            self.assertEqual(connector_conformance.email_ci_matrix(["conformance/exemptions.yaml"]), [])


class CoverageValidationTest(unittest.TestCase):
    def test_optional_clock_requires_rfc3339_timestamp(self) -> None:
        cases = json.loads((Path(__file__).resolve().parents[1] / "conformance/runners/clock_cases.json").read_text())
        for clock in cases["valid"]:
            with self.subTest(clock=clock):
                connector_conformance.validate_scenario_fixed_clock({"name": "fixed", "fixedClock": clock})
        for clock in cases["invalid"]:
            with self.subTest(clock=clock):
                with self.assertRaises(ValueError):
                    connector_conformance.validate_scenario_fixed_clock({"name": "fixed", "fixedClock": clock})

    def validate_fixture(self, scenarios: list[dict[str, object]], error: str) -> None:
        with tempfile.TemporaryDirectory() as directory, patch.object(connector_conformance, "ROOT", Path(directory)), patch.object(connector_conformance, "conformance_exemptions", return_value={}):
            root = Path(directory)
            connector = root / "connectors/example"
            connector.mkdir(parents=True)
            (connector / "connector.yaml").write_text("metadata: example\n")
            fixture = root / "conformance/connectors/example/scenarios.json"
            fixture.parent.mkdir(parents=True)
            fixture.write_text(json.dumps({"schemaVersion": 1, "connector": "example", "scenarios": scenarios}))
            operations = json.dumps({"readItem": {"kind": "query", "branches": ["read"],
                                                   "optionalInputFields": []}})
            with patch.object(connector_conformance.subprocess, "check_output", return_value=operations):
                with self.assertRaisesRegex(ValueError, error):
                    connector_conformance.run_connector(connector, [])

    @staticmethod
    def scenario(name: str, statuses: list[int | None], retry: bool) -> dict[str, object]:
        exchanges = [{"transportFailure": "before-send"} if status is None else {"status": status}
                     for status in statuses]
        expected = {"branch": "" if retry else "read", "failureKind": "", "retry": retry,
                    "retryAfterMs": 0, "uncertain": False,
                    "requestCount": sum(status is not None for status in statuses)}
        if not retry:
            expected["output"] = {}
        return {"name": name, "operation": "readItem", "callId": name, "input": {},
                "exchanges": exchanges, "expected": expected}

    def test_5xx_must_be_first_exchange_of_final_attempt(self) -> None:
        scenarios = [self.scenario("rate", [429], True), self.scenario("server", [200, 503], True),
                     self.scenario("transport", [None], True), self.scenario("read", [200], False)]
        self.validate_fixture(scenarios, "separate 429 and 5xx")

    def test_earlier_attempt_5xx_does_not_count(self) -> None:
        server = self.scenario("server", [503, 200], True)
        server["attempts"] = 2
        server["intermediate"] = [{"failureKind": "AVAILABILITY", "retryAfterMs": 0,
                                   "exchangeCount": 1}]
        scenarios = [self.scenario("rate", [429], True), server,
                     self.scenario("transport", [None], True), self.scenario("read", [200], False)]
        self.validate_fixture(scenarios, "separate 429 and 5xx")

    def test_final_attempt_may_issue_zero_provider_requests(self) -> None:
        terminal = self.scenario("terminal", [200], False)
        terminal["attempts"] = 2
        terminal["intermediate"] = [{"failureKind": "AVAILABILITY", "retryAfterMs": 0,
                                     "exchangeCount": 1}]
        scenarios = [self.scenario("rate", [429], True), self.scenario("server", [503], True),
                     self.scenario("transport", [None], True), terminal]
        self.validate_fixture(scenarios, "no Go reference test")

    def test_transport_failure_required_for_read(self) -> None:
        scenarios = [self.scenario("rate", [429], True), self.scenario("server", [503], True),
                     self.scenario("read", [200], False)]
        self.validate_fixture(scenarios, "transport failure coverage")

    def test_pending_is_rejected(self) -> None:
        scenario = self.scenario("read", [200], False)
        scenario["pending"] = True
        self.validate_fixture([scenario], "unsupported pending")

    def run_mutation_fixture(self, branches: list[str], is_safe_to_repeat: bool,
                             retired_branches: list[str] | None = None, final_branch: str = "written") -> None:
        """Run run_connector on a Python-ported writeItem Mutation whose replays cover only final_branch and Retry."""
        with tempfile.TemporaryDirectory() as directory, patch.object(connector_conformance, "ROOT", Path(directory)), \
                patch.object(connector_conformance, "conformance_exemptions", return_value={}), \
                patch.object(connector_conformance, "run_logged_command"):
            root = Path(directory)
            connector = root / "connectors/example"
            (connector / "go").mkdir(parents=True)
            (connector / "go/zz_generated_conformance_test.go").write_text("package example\n")
            (connector / "python/tests").mkdir(parents=True)
            (connector / "python/pyproject.toml").write_text("[project]\n")
            (connector / "python/tests/test_conformance.py").write_text("")
            (connector / "connector.yaml").write_text("metadata: example\n")
            scenarios = []
            for scenario in (self.scenario("rate", [429], True), self.scenario("server", [503], True),
                             self.scenario("transport", [None], True), self.scenario("written", [200], False)):
                scenario["operation"] = "writeItem"
                scenario["idempotencyKey"] = "key-" + str(scenario["name"])
                if scenario["expected"]["branch"]:
                    scenario["expected"]["branch"] = final_branch
                scenarios.append(scenario)
            fixture = root / "conformance/connectors/example/scenarios.json"
            fixture.parent.mkdir(parents=True)
            fixture.write_text(json.dumps({"schemaVersion": 1, "connector": "example", "scenarios": scenarios}))
            declaration: dict[str, object] = {"kind": "mutation", "branches": branches, "optionalInputFields": []}
            if is_safe_to_repeat:
                declaration["isSafeToRepeat"] = True
            if retired_branches:
                declaration["retiredBranches"] = retired_branches

            def connectorctl_output(command: list[str], **_: object) -> str:
                if command[3] == "language-capabilities":
                    return json.dumps({"operations": ["writeItem"]})
                return json.dumps({"writeItem": declaration})

            with patch.object(connector_conformance.subprocess, "check_output", side_effect=connectorctl_output):
                connector_conformance.run_connector(connector, [])

    def test_safe_mutation_needs_no_uncertain_or_invalid_response_replay(self) -> None:
        self.run_mutation_fixture(["written", "uncertain", "invalidResponse"], is_safe_to_repeat=True)

    def test_limited_mutation_still_needs_uncertainty_replay(self) -> None:
        with self.assertRaisesRegex(ValueError, "writeItem uncertainty coverage"):
            self.run_mutation_fixture(["written", "uncertain"], is_safe_to_repeat=False)

    def test_limited_mutation_still_needs_invalid_response_replay(self) -> None:
        with self.assertRaisesRegex(ValueError, r"writeItem branches: \['invalidResponse'\]"):
            self.run_mutation_fixture(["written", "invalidResponse"], is_safe_to_repeat=False)

    def test_safe_mutation_still_needs_every_other_branch_replay(self) -> None:
        with self.assertRaisesRegex(ValueError, r"writeItem branches: \['providerRejected'\]"):
            self.run_mutation_fixture(["written", "providerRejected", "uncertain"], is_safe_to_repeat=True)

    def test_limited_mutation_needs_no_retired_branch_replay(self) -> None:
        self.run_mutation_fixture(["written", "invalidResponse"], is_safe_to_repeat=False,
                                  retired_branches=["invalidResponse"])

    def test_limited_mutation_needs_no_uncertainty_replay_when_uncertain_is_retired(self) -> None:
        self.run_mutation_fixture(["written", "uncertain"], is_safe_to_repeat=False, retired_branches=["uncertain"])

    def test_retired_branch_does_not_excuse_other_missing_branches(self) -> None:
        with self.assertRaisesRegex(ValueError, r"writeItem branches: \['providerRejected'\]"):
            self.run_mutation_fixture(["written", "providerRejected", "invalidResponse"], is_safe_to_repeat=False,
                                      retired_branches=["invalidResponse"])

    def test_scenario_selecting_a_retired_branch_fails(self) -> None:
        with self.assertRaisesRegex(ValueError, "selects retired branch invalidResponse"):
            self.run_mutation_fixture(["written", "invalidResponse"], is_safe_to_repeat=False,
                                      retired_branches=["invalidResponse"], final_branch="invalidResponse")


class ReplaySelectionTest(unittest.TestCase):
    """CI replays every connector its plan selected plus what the changed paths select."""

    ROOT = connector_conformance.ROOT

    def run_main(self, changed: list[str], *arguments: str) -> list[Path]:
        replayed: list[Path] = []
        with patch.object(connector_conformance, "run_connector", side_effect=lambda connector, *_: replayed.append(connector)), \
                patch.object(connector_conformance, "build_in_repository_java_sdk_once"), \
                patch.object(connector_conformance, "changed_paths", return_value=changed), \
                patch("sys.argv", ["connector_conformance.py", *arguments]), contextlib.redirect_stdout(io.StringIO()):
            connector_conformance.main()
        return sorted(replayed)

    def test_plan_selected_connectors_replay_even_when_no_path_selects_them(self) -> None:
        replayed = self.run_main(["sdkgo/step.go"], "--base", "base-sha", "--head", "HEAD",
                                 "--include-connector", "connectors/stripe", "--include-connector", "connectors/newsapi")
        self.assertEqual([self.ROOT / "connectors/newsapi", self.ROOT / "connectors/stripe"], replayed)

    def test_included_and_changed_connectors_replay_once(self) -> None:
        replayed = self.run_main(["connectors/stripe/go/client.go"], "--base", "base-sha", "--head", "HEAD",
                                 "--include-connector", "connectors/stripe")
        self.assertEqual([self.ROOT / "connectors/stripe"], replayed)

    def test_included_connectors_replay_without_a_base(self) -> None:
        self.assertEqual([self.ROOT / "connectors/stripe"], self.run_main([], "--include-connector", "connectors/stripe"))

    def test_shared_runner_change_still_replays_every_fixture(self) -> None:
        replayed = self.run_main(["script/connector_conformance.py"], "--base", "base-sha", "--head", "HEAD")
        fixtures = (self.ROOT / "conformance/connectors").rglob("scenarios.json")
        self.assertEqual(sorted(self.ROOT / "connectors" / fixture.relative_to(self.ROOT / "conformance/connectors").parent
                                for fixture in fixtures), replayed)


class PackagesWithoutScenariosTest(unittest.TestCase):
    """Every language package needs scenarios on every event, scope, and diff unless its connector is exempt."""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        for connector, package in (("acme/python-only", "python/pyproject.toml"), ("acme/typescript-only", "typescript/package.json"),
                                   ("acme/java-only", "java/gradle.properties"), ("acme/rust-only", "rust/Cargo.toml"),
                                   ("acme/native", "python/pyproject.toml")):
            (self.root / "connectors" / connector / package).parent.mkdir(parents=True)
            (self.root / "connectors" / connector / "connector.yaml").write_text("kind: Connector\n")
            (self.root / "connectors" / connector / package).write_text("{}\n")
        (self.root / "connectors/acme/go-only").mkdir(parents=True)
        (self.root / "connectors/acme/go-only/connector.yaml").write_text("kind: Connector\n")
        (self.root / "conformance/connectors").mkdir(parents=True)
        self.exemptions = {"connectors/acme/native": "native wire protocol"}

    def run_connector(self, connector: str, paths: list[str]) -> str:
        output = io.StringIO()
        with patch.object(connector_conformance, "ROOT", self.root), contextlib.redirect_stdout(output), \
                contextlib.redirect_stderr(output):
            connector_conformance.run_connector(self.root / "connectors" / connector, paths, self.exemptions)
        return output.getvalue()

    def test_package_without_scenarios_fails_for_every_diff(self) -> None:
        # Scope all, an empty diff, and an unknown base reach replay with no changed paths.
        for connector in ("acme/python-only", "acme/typescript-only", "acme/java-only", "acme/rust-only"):
            for paths in ([], ["catalog.yaml"], [f"connectors/{connector}/go/client.go"], [f"connectors/{connector}/python/x.py"]):
                with self.subTest(connector=connector, paths=paths), self.assertRaisesRegex(
                        ValueError, f"connectors/{connector} has no conformance scenarios; add "
                                    f"conformance/connectors/{connector}/scenarios.json or exempt the connector"):
                    self.run_connector(connector, paths)

    def test_exempt_connector_passes_without_scenarios(self) -> None:
        for paths in ([], ["connectors/acme/native/python/x.py"]):
            with self.subTest(paths=paths):
                self.assertIn("connectors/acme/native: exempt (native wire protocol)", self.run_connector("acme/native", paths))

    def test_connector_without_language_packages_needs_no_scenarios(self) -> None:
        self.assertEqual("", self.run_connector("acme/go-only", ["connectors/acme/go-only/go/client.go"]))

    def test_java_and_rust_runners_use_gradle_and_cargo(self) -> None:
        package = self.root / "connectors/acme/java-only/java"
        self.assertFalse(connector_conformance.has_language_conformance_runner("java", package))
        runner = package / "src/test/java/io/superdurable/dex/connectors/acme/ConnectorConformanceTest.java"
        runner.parent.mkdir(parents=True)
        runner.write_text("class ConnectorConformanceTest {}\n")
        self.assertTrue(connector_conformance.has_language_conformance_runner("java", package))
        self.assertEqual(([], (["./gradlew", "--include-build", str(connector_conformance.ROOT / "sdkjava"),
                               "--no-daemon", "--info", "test", "--rerun",
                               "--tests", "*ConnectorConformanceTest"], package)),
                         connector_conformance.language_conformance_commands("java", package))
        rust = self.root / "connectors/acme/rust-only/rust"
        self.assertEqual(([], (["cargo", "test", "--locked", "--test", "conformance"], rust)),
                         connector_conformance.language_conformance_commands("rust", rust))
        self.assertEqual(([], (["cargo", "test", "--locked", "--test", "conformance",
                                "--target-dir", "/tmp/cargo-target"], rust)),
                         connector_conformance.language_conformance_commands("rust", rust, Path("/tmp/cargo-target")))
        lockfile = rust / "Cargo.lock"
        for source in ('', 'source = "registry+https://github.com/rust-lang/crates.io-index"'):
            lockfile.write_text(f'[[package]]\nname = "dex-connectors-sdk"\nversion = "0.1.0"\n{source}\n')
            _, (command, _) = connector_conformance.language_conformance_commands("rust", rust)
            self.assertEqual("--config" in command, not source)
        with patch.object(connector_conformance, "ROOT", self.root):
            self.assertEqual([("rust", rust)], connector_conformance.language_packages(self.root / "connectors/acme/rust-only"))

    def test_removed_language_package_or_partial_fixture_still_requires_scenarios(self) -> None:
        for path in ("connectors/acme/go-only/python/pyproject.toml", "connectors/acme/go-only/rust/Cargo.toml",
                     "connectors/acme/go-only/java/build.gradle", "conformance/connectors/acme/go-only/README.md"):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "connectors/acme/go-only has no conformance scenarios"):
                self.run_connector("acme/go-only", [path])

    def test_every_repository_language_package_has_scenarios_or_an_exemption(self) -> None:
        root = connector_conformance.ROOT
        exemptions = connector_conformance.conformance_exemptions()
        missing = []
        tracked = subprocess.run(["git", "ls-files", "-z", "connectors"], cwd=root, capture_output=True, text=True, check=True).stdout
        for path in filter(None, tracked.split("\0")):
            if not path.endswith(("/python/pyproject.toml", "/typescript/package.json", "/java/gradle.properties",
                                  "/rust/Cargo.toml")):
                continue
            manifest = root / path
            if not (manifest.parents[1] / "connector.yaml").is_file():
                continue
            connector = manifest.parents[1].relative_to(root)
            fixture = root / "conformance" / connector / "scenarios.json"
            if str(connector) not in exemptions and not fixture.is_file():
                missing.append(str(manifest.relative_to(root)))
        self.assertEqual([], sorted(missing))


class ConcurrentConformanceTest(unittest.TestCase):
    """Run connectors concurrently while keeping each log whole and every failure fatal."""

    def test_worker_count_prefers_flag_then_environment_then_cpu_count(self) -> None:
        with patch.dict(os.environ, {"CONFORMANCE_WORKERS": "3"}), \
                patch.object(connector_conformance.os, "cpu_count", return_value=8):
            self.assertEqual(2, connector_conformance.conformance_worker_count(2, 10))
            self.assertEqual(3, connector_conformance.conformance_worker_count(None, 10))
        with patch.dict(os.environ, {"CONFORMANCE_WORKERS": ""}), \
                patch.object(connector_conformance.os, "cpu_count", return_value=8):
            self.assertEqual(8, connector_conformance.conformance_worker_count(None, 10))
            self.assertEqual(5, connector_conformance.conformance_worker_count(None, 5))

    def test_worker_count_rejects_zero(self) -> None:
        with self.assertRaises(ValueError):
            connector_conformance.conformance_worker_count(0, 4)

    def run_self_test(self, names: list[str], connector_test, workers: int) -> tuple[str, list[str]]:
        root = connector_conformance.ROOT
        started: list[str] = []

        def record_and_test(connector: Path, connectorctl: Path, log) -> None:
            started.append(connector.name)
            connector_test(connector, connectorctl, log)

        stdout = io.StringIO()
        with patch.object(connector_conformance.subprocess, "run") as run, \
                patch.object(connector_conformance, "mutation_self_test_connector", side_effect=record_and_test), \
                contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(io.StringIO()):
            try:
                connector_conformance.mutation_self_test([root / "connectors" / name for name in names], workers)
            finally:
                self.assertEqual(["go", "build"], run.call_args_list[0].args[0][:2])
                self.assertEqual(1, run.call_count)
        return stdout.getvalue(), started

    def test_connectors_run_concurrently_with_whole_logs(self) -> None:
        barrier = threading.Barrier(2, timeout=10)

        def connector_test(connector: Path, connectorctl: Path, log) -> None:
            self.assertEqual("connectorctl", connectorctl.name)
            print(f"{connector.name} first", file=log)
            barrier.wait()
            print(f"{connector.name} second", file=log)

        output, started = self.run_self_test(["alpha", "beta"], connector_test, 2)
        self.assertEqual({"alpha", "beta"}, set(started))
        for name in ("alpha", "beta"):
            self.assertIn(f"{name} first\n{name} second\n", output)
            self.assertIn(f"Mutation self-test: connectors/{name} passed", output)

    def test_mutation_self_test_deletes_its_cargo_target_directory(self) -> None:
        target_directories: list[Path] = []

        def mutate(connector: Path, connectorctl: Path, cargo_target_directory: Path, log) -> None:
            self.assertTrue(cargo_target_directory.is_dir())
            target_directories.append(cargo_target_directory)
            if connector.name == "beta":
                raise AssertionError("beta rust runner accepted exchange mutation")

        with patch.object(connector_conformance, "mutate_connector_fixtures", side_effect=mutate):
            connector_conformance.mutation_self_test_connector(Path("alpha"), Path("connectorctl"), io.StringIO())
            with self.assertRaisesRegex(AssertionError, "beta rust runner"):
                connector_conformance.mutation_self_test_connector(Path("beta"), Path("connectorctl"), io.StringIO())
        self.assertEqual(2, len(set(target_directories)))
        self.assertFalse(any(directory.exists() for directory in target_directories))

    def test_java_sdk_builds_once_before_concurrent_java_replays(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, runner in (("java", "java/src/test/java/acme/ConnectorConformanceTest.java"),
                                 ("rust", "rust/tests/conformance.rs"), ("go", "go/go.mod")):
                package_file = {"java": "java/gradle.properties", "rust": "rust/Cargo.toml"}.get(name)
                for path in filter(None, (package_file, runner)):
                    (root / "connectors" / name / path).parent.mkdir(parents=True, exist_ok=True)
                    (root / "connectors" / name / path).write_text("")
            events: list[str] = []

            def record_command(command: list[str], **kwargs) -> subprocess.CompletedProcess:
                events.append(f"build {' '.join(command)} in {kwargs['cwd'].relative_to(root)}")
                return subprocess.CompletedProcess(command, 0)

            def check(connector: Path, log) -> None:
                events.append(f"check {connector.name}")

            for names, workers, expected_builds in ((["java", "rust", "go"], 3, 1), (["java", "rust"], 1, 0),
                                                    (["rust", "go"], 2, 0)):
                with self.subTest(names=names, workers=workers):
                    events.clear()
                    with patch.object(connector_conformance, "ROOT", root), \
                            patch.object(connector_conformance.subprocess, "run", side_effect=record_command), \
                            contextlib.redirect_stdout(io.StringIO()):
                        connector_conformance.check_connectors_concurrently(
                            [root / "connectors" / name for name in names], check, workers, "Conformance")
                    self.assertEqual(["build ./gradlew --no-daemon jar in sdkjava"] * expected_builds,
                                     events[:expected_builds])
                    self.assertEqual(sorted(f"check {name}" for name in names), sorted(events[expected_builds:]))

    def test_failure_names_connector_and_is_raised(self) -> None:
        def connector_test(connector: Path, connectorctl: Path, log) -> None:
            if connector.name == "beta":
                raise AssertionError(f"{connector.name} python runner accepted exchange mutation")

        with self.assertRaisesRegex(AssertionError, "beta python runner accepted exchange mutation"):
            self.run_self_test(["alpha", "beta", "gamma"], connector_test, 1)

    def test_build_failure_output_reaches_the_log(self) -> None:
        def connector_test(connector: Path, connectorctl: Path, log) -> None:
            connector_conformance.run_logged_command(
                [sys.executable, "-c", "print('npm ci broke'); raise SystemExit(3)"], connector, log)

        stdout = io.StringIO()
        real_run = subprocess.run

        def skip_connectorctl_build(command: list[str], **kwargs) -> subprocess.CompletedProcess:
            if command[:2] == ["go", "build"]:
                return subprocess.CompletedProcess(command, 0)
            return real_run(command, **kwargs)

        with patch.object(connector_conformance.subprocess, "run", side_effect=skip_connectorctl_build), \
                patch.object(connector_conformance, "mutation_self_test_connector", side_effect=connector_test), \
                contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(subprocess.CalledProcessError):
                connector_conformance.mutation_self_test([connector_conformance.ROOT / "script"], 1)
        self.assertIn("npm ci broke", stdout.getvalue())
        self.assertIn("Mutation self-test: script FAILED", stdout.getvalue())


    def test_replay_buffers_each_connectors_output(self) -> None:
        replayed = []

        def replay(connector: Path, paths: list[str], exemptions: dict[str, str], log) -> None:
            replayed.append(connector.name)
            print(f"replayed {connector.name}", file=log)

        stdout = io.StringIO()
        with patch.object(connector_conformance, "run_connector", side_effect=replay), \
                patch.object(connector_conformance, "build_in_repository_java_sdk_once"), \
                patch("sys.argv", ["connector_conformance.py", "--include-connector", "connectors/stripe",
                                   "--include-connector", "connectors/newsapi", "--workers", "2"]), \
                contextlib.redirect_stdout(stdout):
            connector_conformance.main()
        self.assertEqual(["newsapi", "stripe"], sorted(replayed))
        self.assertIn("Conformance: connectors/stripe\nreplayed stripe\nConformance: connectors/stripe passed", stdout.getvalue())

    def test_shards_partition_connectors(self) -> None:
        connectors = [Path(f"/repository/connectors/{name}") for name in "edcba"]
        shards = [connector_conformance.select_conformance_shard(connectors, index, 3) for index in range(3)]
        self.assertEqual(sorted(connectors), sorted(connector for shard in shards for connector in shard))
        self.assertEqual([Path("/repository/connectors/a"), Path("/repository/connectors/d")], shards[0])
        for index, count in ((3, 3), (-1, 3), (0, 0)):
            with self.subTest(index=index, count=count), self.assertRaises(ValueError):
                connector_conformance.select_conformance_shard(connectors, index, count)

    def test_mutation_self_test_checks_only_its_shard(self) -> None:
        tested = []
        with patch.object(connector_conformance, "mutation_self_test",
                          side_effect=lambda connectors, workers: tested.extend(connectors)), \
                patch.dict(os.environ, {"CONFORMANCE_SHARD_INDEX": "1", "CONFORMANCE_SHARD_COUNT": "2"}), \
                patch("sys.argv", ["connector_conformance.py", "--mutation-self-test", "--connector", "connectors/a",
                                   "--connector", "connectors/b", "--connector", "connectors/c"]):
            connector_conformance.main()
        self.assertEqual([connector_conformance.ROOT / "connectors/b"], tested)

    def test_ci_matrix_shards_full_runs_and_keeps_small_runs_in_one_job(self) -> None:
        def shard_count(paths: list[str], has_base: bool, planned: int) -> int:
            matrix = connector_conformance.conformance_ci_matrix(paths, has_base, planned)
            self.assertEqual(list(range(len(matrix))), [shard["shard_index"] for shard in matrix])
            self.assertEqual({len(matrix)}, {shard["shard_count"] for shard in matrix})
            return len(matrix)

        maximum = connector_conformance.CONFORMANCE_MAX_SHARD_COUNT
        self.assertEqual(1, shard_count(["connectors/stripe/go/client.go"], True, 1))
        self.assertEqual(1, shard_count(["connectors/stripe/go/client.go"], True, 20))
        self.assertEqual(2, shard_count(["sdkgo/step.go"], True, 21))
        self.assertEqual(maximum, shard_count(["sdkgo/step.go"], True, 500))
        self.assertEqual(maximum, shard_count([], False, 1))
        self.assertEqual(maximum, shard_count(["conformance/runners/python/connector_scenarios.py"], True, 1))
        self.assertEqual(maximum, shard_count(["script/connector_conformance.py"], True, 0))
        self.assertEqual(maximum, shard_count(["cmd/connectorctl/conformance_operations.go"], True, 0))

if __name__ == "__main__":
    unittest.main()
