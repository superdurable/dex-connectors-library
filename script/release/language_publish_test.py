# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

"""Tests for language release selection and PyPI project-creation deferral."""

import fnmatch
import hashlib
import json
import os
import re
import struct
import subprocess
import tarfile
import tempfile
import textwrap
import unittest
import urllib.error
import zipfile
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from script.release import component_release, language_publish


def item(name: str, language: str = "python") -> dict[str, str]:
    return {"directory": f"connectors/{name}", "tag_prefix": f"connectors/{name}/{language}/", "version": "v0.1.0",
            "package": f"dex-connector-{name}", "language": language}


def go_item(name: str, release_state: str, version: str = "v0.1.0") -> dict[str, str]:
    return {"directory": f"connectors/{name}", "manifest_path": f"connectors/{name}/connector.yaml",
            "tag_prefix": f"connectors/{name}/go/", "version": version, "display_name": name,
            "release_state": release_state}


def go_tags(entries: list[dict[str, str]]) -> list[str]:
    return [entry["tag_prefix"] + entry["version"] for entry in entries]


def names(entries: list[dict[str, str]]) -> list[str]:
    return [entry["package"].removeprefix("dex-connector-").removeprefix("@superdurable/connector-")
            for entry in entries]


def tag(name: str, language: str = "python", version: str = "v0.1.0") -> str:
    return f"connectors/{name}/{language}/{version}"


def never_on_pypi(_package: str, _version: str) -> bool:
    return False


def package_from_directory(directory: str, _tag: str) -> str:
    return "dex-connector-" + directory.removeprefix("connectors/")


def select(items: list[dict[str, str]], first_publish_limit: int, **options) -> dict[str, object]:
    options.setdefault("release_package", package_from_directory)
    return language_publish.select_release_matrices(items, first_publish_limit, **options)


class SelectReleaseMatricesTests(unittest.TestCase):
    def test_python_first_releases_go_to_github_first_and_keep_updates(self) -> None:
        items = [item("existing"), item("new-one"), item("npm-new", "typescript"), item("new-two"),
                 item("new-three"), item("completed")]
        selection = select(
            items, 2, github_release_limit=2, completed_tags={tag("completed")},
            project_exists=lambda _language, package: package in {"dex-connector-existing", "dex-connector-completed"},
            pypi_release_exists=lambda package, _version: package == "dex-connector-completed")
        self.assertEqual(["existing"], names(selection["updates"]))
        self.assertEqual(["npm-new"], names(selection["first"]))
        self.assertEqual(["new-one", "new-two"], names(selection["github_first"]))
        self.assertEqual(["github_first_release"] * 2,
                         [entry["pypi_deferred_reason"] for entry in selection["github_first"]])
        self.assertTrue(all(entry["first_publish"] for entry in selection["github_first"]))
        self.assertEqual([], selection["pypi_pending"])
        self.assertEqual(["new-three"], names(selection["deferred"]))
        self.assertEqual("github_release_cap", selection["deferred"][0]["defer_reason"])
        self.assertEqual([0, 1, 2, 3], [entry["artifact_index"] for entry in
                                        selection["updates"] + selection["first"] + selection["github_first"]])
        self.assertEqual(5, selection["pending_count"])

    def test_completed_github_release_missing_from_pypi_queues_a_pypi_only_upload(self) -> None:
        items = [item("existing-project"), item("new-project"), item("on-pypi"), item("npm-done", "typescript")]
        selection = select(
            items, 3, completed_tags={tag("existing-project"), tag("new-project"), tag("on-pypi"),
                                      tag("npm-done", "typescript"), "sdkpython/v0.8.0"},
            project_exists=lambda _language, package: package != "dex-connector-new-project",
            pypi_release_exists=lambda package, _version: package == "dex-connector-on-pypi")
        self.assertEqual(["existing-project", "new-project"], names(selection["pypi_pending"]))
        self.assertNotIn("first_publish", selection["pypi_pending"][0])
        self.assertTrue(selection["pypi_pending"][1]["first_publish"])
        self.assertTrue(all(entry["github_released"] for entry in selection["pypi_pending"]))
        self.assertEqual({"directory": "connectors/existing-project", "tag_prefix": "connectors/existing-project/python/",
                          "version": "v0.1.0", "language": "python", "github_released": True,
                          "package": "dex-connector-existing-project"}, selection["pypi_pending"][0])
        self.assertEqual([], selection["updates"] + selection["first"] + selection["github_first"])
        self.assertEqual(2, selection["pending_count"])

    def test_version_bump_keeps_an_earlier_pending_pypi_upload(self) -> None:
        bumped = item("acme")
        bumped["version"] = "v0.2.0"
        packages = []

        def release_package(directory, release_tag):
            packages.append(release_tag)
            return "dex-connector-acme-renamed" if release_tag.endswith("v0.1.0") else "dex-connector-acme"

        selection = select(
            [bumped], 3, completed_tags={tag("acme")}, release_package=release_package,
            project_exists=lambda _language, _package: False, pypi_release_exists=never_on_pypi)
        self.assertEqual([("connectors/acme/python/", "v0.1.0", "dex-connector-acme-renamed")],
                         [(entry["tag_prefix"], entry["version"], entry["package"])
                          for entry in selection["pypi_pending"]])
        self.assertEqual(["v0.2.0"], [entry["version"] for entry in selection["github_first"]])
        self.assertEqual([tag("acme")], packages)

    def test_zero_first_publish_limit_pauses_new_projects_only(self) -> None:
        selection = select(
            [], 0, completed_tags={tag("existing"), tag("fresh")},
            project_exists=lambda _language, package: package.endswith("existing"),
            pypi_release_exists=never_on_pypi)
        self.assertEqual(["existing"], names(selection["pypi_pending"]))
        self.assertEqual(["fresh"], names(selection["deferred"]))
        self.assertEqual({"first_publish_cap"}, {entry["defer_reason"] for entry in selection["deferred"]})

    def test_pending_pypi_uploads_run_oldest_github_release_first(self) -> None:
        created_at = {tag("alpha"): "2026-11-06T09:00:00Z", tag("zeta"): "2026-11-05T09:00:00Z",
                      tag("beta"): "2026-11-05T09:00:00Z"}
        selection = select(
            [], 2, completed_tags={tag("alpha"), tag("zeta"), tag("beta"), tag("undated")},
            release_created_at=created_at,
            project_exists=lambda _language, _package: False, pypi_release_exists=never_on_pypi)
        self.assertEqual(["beta", "zeta"], names(selection["pypi_pending"]))
        self.assertEqual(["alpha", "undated"], names(selection["deferred"]))
        self.assertEqual({"first_publish_cap"}, {entry["defer_reason"] for entry in selection["deferred"]})

    def test_targeted_repair_uploads_only_its_connector_versions(self) -> None:
        created_at = {tag("other-a"): "2026-11-01T00:00:00Z", tag("other-b"): "2026-11-02T00:00:00Z",
                      tag("other-c"): "2026-11-03T00:00:00Z", tag("target"): "2026-11-04T00:00:00Z",
                      tag("target", version="v0.2.0"): "2026-11-05T00:00:00Z",
                      tag("target/nested"): "2026-10-01T00:00:00Z", tag("targeted"): "2026-10-01T00:00:00Z"}
        target = item("target")
        target["version"] = "v0.3.0"
        for scope, expected_pending in (
                ("connectors/target", [tag("target"), tag("target", version="v0.2.0")]),
                (None, [tag("target/nested"), tag("targeted"), tag("other-a")])):
            with self.subTest(scope=scope):
                selection = select(
                    [dict(target)], 3, completed_tags=set(created_at), release_created_at=created_at,
                    pending_upload_directory=scope,
                    project_exists=lambda _language, _package: False, pypi_release_exists=never_on_pypi)
                self.assertEqual(expected_pending, [entry["tag_prefix"] + entry["version"]
                                                    for entry in selection["pypi_pending"]])
                self.assertEqual(["v0.3.0"], [entry["version"] for entry in selection["github_first"]])
        with self.assertRaisesRegex(ValueError, "not a connector directory"):
            select([], 3, pending_upload_directory="connectors/../target")

    def test_completed_tags_accept_every_valid_connector_directory(self) -> None:
        completed = {"connectors/acme/chat_api/python/v0.1.0", "connectors/acme/python/tools/python/v0.1.0",
                     "connectors/../acme/python/v0.1.0", "connectors//acme/python/v0.1.0", "connectors/python/v0.1.0",
                     "connectors/acme/python/v0.1.0-rc.1", "sdkpython/v0.8.0", "connectors/acme/typescript/v0.1.0"}
        selection = select([], 5, completed_tags=completed, project_exists=lambda _language, _package: True,
                           pypi_release_exists=never_on_pypi)
        self.assertEqual([("connectors/acme/chat_api", "v0.1.0"), ("connectors/acme/python/tools", "v0.1.0")],
                         [(entry["directory"], entry["version"]) for entry in selection["pypi_pending"]])
        self.assertEqual("connectors/acme/chat_api/python/", selection["pypi_pending"][0]["tag_prefix"])

    def test_later_versions_of_a_queued_new_project_share_its_slot(self) -> None:
        completed = {tag("acme"), tag("acme", version="v0.2.0"), tag("other")}
        created_at = {tag("acme"): "2026-11-01T00:00:00Z", tag("acme", version="v0.2.0"): "2026-11-02T00:00:00Z",
                      tag("other"): "2026-11-03T00:00:00Z"}
        selection = select(
            [], 1, completed_tags=completed, release_created_at=created_at,
            project_exists=lambda _language, _package: False, pypi_release_exists=never_on_pypi)
        self.assertEqual(["v0.1.0", "v0.2.0"], [entry["version"] for entry in selection["pypi_pending"]])
        self.assertTrue(all(entry["first_publish"] for entry in selection["pypi_pending"]))
        self.assertEqual(["other"], names(selection["deferred"]))

    def test_pending_pypi_uploads_take_project_slots_before_new_releases(self) -> None:
        items = [item("new-release"), item("pending-one"), item("pending-two"), item("pending-three")]
        selection = select(
            items, 2, completed_tags={tag("pending-one"), tag("pending-two"), tag("pending-three")},
            project_exists=lambda _language, _package: False, pypi_release_exists=never_on_pypi)
        self.assertEqual(["pending-one", "pending-three"], names(selection["pypi_pending"]))
        self.assertEqual(["new-release"], names(selection["github_first"]))
        self.assertEqual(["pending-two"], names(selection["deferred"]))
        self.assertEqual("first_publish_cap", selection["deferred"][0]["defer_reason"])
        self.assertTrue(selection["deferred"][0]["github_released"])

    def test_pypi_lookup_failure_for_completed_release_is_reported_without_an_upload(self) -> None:
        def pypi_release_exists(_package, _version):
            raise RuntimeError("PyPI unavailable")

        selection = select(
            [item("completed")], 3, completed_tags={tag("completed")},
            project_exists=lambda _language, _package: False, pypi_release_exists=pypi_release_exists)
        self.assertEqual([], selection["pypi_pending"])
        self.assertEqual([tag("completed")], [entry["tag_prefix"] + entry["version"] for entry in selection["deferred"]])
        self.assertEqual("registry_lookup_failure", selection["deferred"][0]["defer_reason"])
        self.assertTrue(selection["deferred"][0]["github_released"])
        self.assertEqual(1, selection["pending_count"])

    def test_reads_package_from_the_release_tag_and_rejects_unreachable_tags(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            repository = Path(temporary)

            def git(*arguments: str) -> None:
                subprocess.run(("git", *arguments), cwd=repository, check=True, capture_output=True)

            git("init", "-q", "-b", "main")
            git("config", "user.email", "test@example.com")
            git("config", "user.name", "Test")
            pyproject = repository / "connectors/acme/python/pyproject.toml"
            pyproject.parent.mkdir(parents=True)
            pyproject.write_text('[project]\nname = "dex-connector-acme-old"\n', encoding="utf-8")
            git("add", ".")
            git("commit", "-q", "-m", "release")
            git("tag", tag("acme"))
            pyproject.write_text('[project]\nname = "dex-connector-acme"\n', encoding="utf-8")
            git("commit", "-q", "-am", "rename")
            git("checkout", "-q", "-b", "side")
            git("commit", "-q", "--allow-empty", "-m", "side")
            git("tag", tag("acme", version="v0.9.0"))
            git("checkout", "-q", "main")
            previous_directory = os.getcwd()
            os.chdir(repository)
            try:
                self.assertEqual("dex-connector-acme-old",
                                 language_publish.read_release_package("connectors/acme", tag("acme")))
                with self.assertRaisesRegex(RuntimeError, "not reachable"):
                    language_publish.read_release_package("connectors/acme", tag("acme", version="v0.9.0"))
            finally:
                os.chdir(previous_directory)

    def test_rejects_invalid_limits(self) -> None:
        with self.assertRaisesRegex(ValueError, "PyPI first publish limit must not be negative"):
            language_publish.select_release_matrices([], -1)
        with self.assertRaisesRegex(ValueError, "GitHub first release limit must be positive"):
            language_publish.select_release_matrices([], 1, github_release_limit=0)

    def test_main_release_skips_historical_pypi_lookups(self) -> None:
        selection = select([], 3, completed_tags={tag("pending")}, include_pending_pypi=False,
                           release_package=lambda _directory, _tag: self.fail("historical tag was read"))
        self.assertEqual([], selection["pypi_pending"])
        self.assertEqual(0, selection["pending_count"])

    def test_standalone_pypi_summary_names_deferred_reasons(self) -> None:
        pending = [dict(item("queued"), github_released=True)]
        deferred = [dict(item("capped"), github_released=True, defer_reason="first_publish_cap")]
        with tempfile.TemporaryDirectory() as temporary:
            output, summary = Path(temporary) / "output", Path(temporary) / "summary"
            with patch.dict(os.environ, GITHUB_STEP_SUMMARY=str(summary)):
                language_publish.write_pending_pypi_selection_outputs(output, pending, deferred)
            self.assertIn("pypi_pending_count=1", output.read_text())
            self.assertIn("connectors/capped/python/v0.1.0 (first_publish_cap)", summary.read_text())

    def test_lookup_failure_defers_one_language_without_stopping_others(self) -> None:
        def project_exists(_language, package):
            if package == "dex-connector-unavailable":
                raise RuntimeError("registry unavailable")
            return False

        selection = language_publish.select_release_matrices(
            [item("unavailable"), item("available")], 1, project_exists=project_exists)
        self.assertEqual(["dex-connector-available"], [entry["package"] for entry in selection["github_first"]])
        self.assertEqual(["dex-connector-unavailable"], [entry["package"] for entry in selection["deferred"]])
        self.assertEqual("registry_lookup_failure", selection["deferred"][0]["defer_reason"])

    def test_caps_github_first_releases_by_default(self) -> None:
        selection = language_publish.select_release_matrices(
            [item(f"project-{index}") for index in range(300)], 3,
            project_exists=lambda _language, _package: False)
        self.assertEqual(language_publish.GITHUB_FIRST_RELEASE_LIMIT, len(selection["github_first"]))
        self.assertEqual(300 - language_publish.GITHUB_FIRST_RELEASE_LIMIT, len(selection["deferred"]))

    def test_defers_after_selected_matrix_reaches_256(self) -> None:
        selection = language_publish.select_release_matrices(
            [item(f"existing-{index}") for index in range(300)] + [item("npm-new", "typescript")], 3,
            project_exists=lambda _language, package: package.startswith("dex-connector-existing"))
        self.assertEqual(256, len(selection["updates"]))
        self.assertEqual([], selection["first"])
        self.assertEqual(45, len(selection["deferred"]))
        self.assertEqual({"matrix_limit"}, {entry["defer_reason"] for entry in selection["deferred"]})

    def test_writes_github_first_and_pypi_pending_outputs(self) -> None:
        selection = select(
            [item("new"), item("pending")], 3, completed_tags={tag("pending")},
            project_exists=lambda _language, _package: False, pypi_release_exists=never_on_pypi)
        with tempfile.TemporaryDirectory() as temporary:
            output_path = Path(temporary) / "output"
            language_publish.write_selection_outputs(output_path, selection, {"selected": [], "deferred": []})
            outputs = dict(line.split("=", 1) for line in output_path.read_text(encoding="utf-8").splitlines())
        self.assertEqual("1", outputs["github_first_count"])
        self.assertEqual("1", outputs["pypi_pending_count"])
        self.assertEqual("1", outputs["language_count"])
        self.assertEqual(["dex-connector-new"],
                         [entry["package"] for entry in json.loads(outputs["language_matrix"])["include"]])
        self.assertEqual(["dex-connector-pending"],
                         [entry["package"] for entry in json.loads(outputs["pypi_pending_matrix"])["include"]])


class SelectGoReleasesTests(unittest.TestCase):
    def test_caps_pending_releases_with_updates_before_first_releases_in_catalog_order(self) -> None:
        items = [go_item("alpha", "first_release"), go_item("bravo", "update", "v0.2.0"),
                 go_item("charlie", "first_release"), go_item("delta", "update", "v1.1.0"),
                 go_item("echo", "first_release")]
        selection = language_publish.select_go_releases(items, 3, set())
        self.assertEqual(["connectors/bravo/go/v0.2.0", "connectors/delta/go/v1.1.0", "connectors/alpha/go/v0.1.0"],
                         go_tags(selection["selected"]))
        self.assertEqual(["connectors/charlie/go/v0.1.0", "connectors/echo/go/v0.1.0"], go_tags(selection["deferred"]))
        self.assertEqual({"go_release_cap"}, {entry["defer_reason"] for entry in selection["deferred"]})
        self.assertTrue(all("release_state" not in entry for entry in selection["selected"] + selection["deferred"]))
        self.assertTrue(all("defer_reason" not in entry for entry in selection["selected"]))

    def test_selection_is_stable_across_runs(self) -> None:
        def items() -> list[dict[str, str]]:
            return [go_item(f"connector-{index:03}", "first_release") for index in range(100)]

        first_run = language_publish.select_go_releases(items(), language_publish.GO_RELEASE_LIMIT, set())
        second_run = language_publish.select_go_releases(items(), language_publish.GO_RELEASE_LIMIT, set())
        self.assertEqual(go_tags(first_run["selected"]), go_tags(second_run["selected"]))
        self.assertEqual(15, len(first_run["selected"]))
        self.assertEqual(85, len(first_run["deferred"]))
        self.assertEqual("connectors/connector-000/go/v0.1.0", go_tags(first_run["selected"])[0])

    def test_tagged_versions_are_never_deferred_and_only_incomplete_ones_take_slots(self) -> None:
        items = [go_item("complete", "tagged"), go_item("incomplete", "tagged"), go_item("update", "update", "v0.2.0"),
                 go_item("new", "first_release")]
        selection = language_publish.select_go_releases(items, 2, {"connectors/complete/go/v0.1.0"})
        self.assertEqual(["connectors/complete/go/v0.1.0", "connectors/incomplete/go/v0.1.0",
                          "connectors/update/go/v0.2.0"], go_tags(selection["selected"]))
        self.assertEqual(["connectors/new/go/v0.1.0"], go_tags(selection["deferred"]))

        tagged = [go_item(f"tagged-{index}", "tagged") for index in range(4)]
        selection = language_publish.select_go_releases(tagged + [go_item("new", "first_release")], 2, None)
        self.assertEqual(4, len(selection["selected"]), "a tagged version beyond the limit still runs")
        self.assertEqual(["connectors/new/go/v0.1.0"], go_tags(selection["deferred"]))

    def test_rejects_more_mandatory_tagged_jobs_than_one_matrix_holds(self) -> None:
        limit = language_publish.MAXIMUM_GITHUB_MATRIX_JOBS
        completed = {f"connectors/tagged-{index:03}/go/v0.1.0" for index in range(limit)}
        tagged = [go_item(f"tagged-{index:03}", "tagged") for index in range(limit)]
        selection = language_publish.select_go_releases(tagged + [go_item("new", "first_release")], 15, completed)
        self.assertEqual((limit, 1), (len(selection["selected"]), len(selection["deferred"])))
        tagged = [go_item(f"tagged-{index:03}", "tagged") for index in range(limit + 1)]
        with self.assertRaisesRegex(ValueError, "tagged versions"):
            language_publish.select_go_releases(tagged, 15, completed)

    def test_rejects_invalid_limits_and_unknown_states(self) -> None:
        for limit in (0, language_publish.MAXIMUM_GITHUB_MATRIX_JOBS + 1):
            with self.subTest(limit=limit), self.assertRaisesRegex(ValueError, "Go release limit"):
                language_publish.select_go_releases([], limit, set())
        with self.assertRaisesRegex(ValueError, "unknown release_state"):
            language_publish.select_go_releases([{"directory": "connectors/acme"}], 1, set())

    def test_language_packages_wait_for_their_deferred_go_release(self) -> None:
        lookups = []

        def project_exists(language: str, package: str) -> bool:
            lookups.append(package)
            return False

        selection = select(
            [item("released"), item("deferred"), item("deferred", "typescript"), item("released", "typescript")], 3,
            github_release_limit=1, deferred_go_directories=frozenset({"connectors/deferred"}),
            project_exists=project_exists, pypi_release_exists=never_on_pypi)
        self.assertEqual(["released"], names(selection["github_first"]))
        self.assertEqual(["released"], names(selection["first"]))
        self.assertEqual([("connectors/deferred/python/", "go_release_deferred"),
                          ("connectors/deferred/typescript/", "go_release_deferred")],
                         [(entry["tag_prefix"], entry["defer_reason"]) for entry in selection["deferred"]])
        self.assertNotIn("dex-connector-deferred", lookups)
        self.assertEqual(4, selection["pending_count"])

    def test_java_and_rust_sdk_holds_defer_or_reject_without_stopping_other_languages(self) -> None:
        registry_lookups = []
        hold_lookups = []
        holds = {"connectors/acme/java/": ("sdk_release_pending", "its required SDK release does not exist yet"),
                 "connectors/acme/rust/": ("rust_registry_lock_pending", "Cargo.lock still locks a path SDK"),
                 "connectors/wrong/java/": ("sdk_requirement_invalid", "it requires sdkjava/v0.1.9")}

        def project_exists(language: str, package: str) -> bool:
            registry_lookups.append((language, package))
            return False

        def sdk_release_hold(entry: dict[str, str]) -> tuple[str, str] | None:
            hold_lookups.append(entry["tag_prefix"])
            return holds.get(entry["tag_prefix"])

        selection = select(
            [item("acme"), item("acme", "typescript"), item("acme", "java"), item("acme", "rust"),
             item("wrong", "java"), item("released-sdk", "rust")], 3,
            project_exists=project_exists, pypi_release_exists=never_on_pypi, sdk_release_hold=sdk_release_hold)
        self.assertEqual(["acme"], names(selection["github_first"]))
        self.assertEqual(["acme", "released-sdk"], names(selection["first"]))
        self.assertEqual([("connectors/acme/java/", "sdk_release_pending"),
                          ("connectors/acme/rust/", "rust_registry_lock_pending")],
                         [(entry["tag_prefix"], entry["defer_reason"]) for entry in selection["deferred"]])
        self.assertEqual([("connectors/wrong/java/", "sdk_requirement_invalid")],
                         [(entry["tag_prefix"], entry["reject_reason"]) for entry in selection["rejected"]])
        self.assertEqual(["connectors/acme/java/", "connectors/acme/rust/", "connectors/wrong/java/",
                          "connectors/released-sdk/rust/"], hold_lookups,
                         "only Java and Rust packages check their SDK release")
        self.assertEqual([("python", "dex-connector-acme"), ("typescript", "dex-connector-acme"),
                          ("rust", "dex-connector-released-sdk")], registry_lookups)
        self.assertEqual(6, selection["pending_count"])

        with tempfile.TemporaryDirectory() as temporary:
            summary = language_publish.summarize(selection["updates"] + selection["first"]
                                                 + selection["github_first"], Path(temporary),
                                                 selection["deferred"], selection["rejected"])
            summary_path = Path(temporary) / "summary.md"
            language_publish.write_step_summary(summary_path, summary)
            summary_text = summary_path.read_text(encoding="utf-8")
        self.assertIn("connectors/wrong/java/v0.1.0", summary["failed"])
        self.assertEqual({"connectors/wrong/java/v0.1.0": "sdk_requirement_invalid"}, summary["failed_reasons"])
        self.assertIn("connectors/wrong/java/v0.1.0 (sdk_requirement_invalid)", summary_text)
        self.assertIn("connectors/acme/rust/v0.1.0 (rust_registry_lock_pending)", summary_text)


    def test_select_command_writes_capped_go_matrix_and_defers_its_languages(self) -> None:
        go_items = [go_item(f"connector-{index:03}", "first_release") for index in range(100)]
        language_items = [item(f"connector-{index:03}", language)
                          for index in range(100) for language in ("python", "typescript")]
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            matrix_output = directory / "matrix"
            github_output = directory / "output"
            summary_path = directory / "summary.md"
            matrix_output.write_text(f"matrix={json.dumps({'include': go_items})}\ncount=100\n"
                                     f"language_matrix={json.dumps({'include': language_items})}\n"
                                     "language_count=200\n", encoding="utf-8")
            arguments = ["language_publish.py", "select", "--matrix-output", str(matrix_output),
                         "--github-output", str(github_output), "--go-release-limit", "15",
                         "--first-publish-limit", "3", "--github-release-limit", "15"]
            with patch.object(language_publish, "list_completed_go_tags", return_value=set()), \
                 patch.object(language_publish, "list_completed_language_tags", return_value=set()), \
                 patch.object(language_publish, "has_registry_url", return_value=False) as registry_lookup, \
                 patch.object(language_publish, "select_pending_pypi_uploads", return_value=[]), \
                 patch.object(language_publish.sys, "argv", arguments), \
                 patch.dict(os.environ, {"LANGUAGE_SELECTION_PATH": str(directory / "selection.json"),
                                         "GITHUB_STEP_SUMMARY": str(summary_path)}):
                self.assertEqual(0, language_publish.main())
            self.assertEqual(30, registry_lookup.call_count, "deferred packages skip registry lookups")
            outputs = dict(line.split("=", 1) for line in github_output.read_text(encoding="utf-8").splitlines())
            selection = json.loads((directory / "selection.json").read_text(encoding="utf-8"))
            summary = summary_path.read_text(encoding="utf-8")
        go_matrix = json.loads(outputs["matrix"])["include"]
        self.assertEqual(("15", "85"), (outputs["count"], outputs["go_deferred_count"]))
        self.assertEqual([f"connectors/connector-{index:03}" for index in range(15)],
                         [entry["directory"] for entry in go_matrix])
        self.assertTrue(all("release_state" not in entry for entry in go_matrix))
        self.assertEqual(("15", "15", "30"), (outputs["github_first_count"], outputs["first_count"],
                                              outputs["language_count"]))
        released_directories = {entry["directory"] for entry in go_matrix}
        self.assertTrue(all(entry["directory"] in released_directories
                            for entry in json.loads(outputs["language_matrix"])["include"]))
        self.assertEqual("170", outputs["deferred_count"])
        self.assertEqual({"go_release_deferred"}, {entry["defer_reason"] for entry in selection["deferred"]})
        self.assertEqual(85, len(selection["go_deferred"]))
        self.assertIn("- deferred (go_release_cap): 85", summary)


class SDKReadinessLookup(component_release.DependencyReleaseLookup):
    """Reads tags and main reachability from the temporary repository and fakes GitHub releases and registries."""

    def __init__(self) -> None:
        super().__init__("main")
        self.sdk_assets: dict[str, frozenset[str]] = {}
        self.published: set[tuple[str, str]] = set()
        self.release_lookups: list[str] = []

    def mark_ready(self, language: str, version: str) -> None:
        self.sdk_assets[component_release.LANGUAGE_SDK_TAG_PREFIXES[language] + "v" + version] = frozenset(
            {"language-release.json"})
        self.published.add((language, version))

    def release_asset_names(self, tag: str, allow_missing: bool = False) -> frozenset[str]:
        self.release_lookups.append(tag)
        return self.sdk_assets.get(tag, frozenset())

    def is_language_sdk_published(self, language: str, version: str) -> bool:
        return (language, version) in self.published


class SDKReleaseHoldFinderTests(unittest.TestCase):
    """Runs SDKReleaseHoldFinder against a temporary git repository with Java and Rust packages."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repository = Path(temporary.name)
        self.git("init", "-b", "main")
        self.write_sdks("0.1.0")
        self.write_java_package("0.1.0")
        self.write_rust_package("0.1.0", lock_source=None)
        self.commit("initial packages")
        previous = Path.cwd()
        os.chdir(self.repository)
        self.addCleanup(os.chdir, previous)
        self.lookup = SDKReadinessLookup()

    def git(self, *arguments: str) -> None:
        subprocess.run(("git", *arguments), cwd=self.repository, check=True, capture_output=True)

    def commit(self, message: str) -> None:
        self.git("add", ".")
        self.git("-c", "user.name=Release Test", "-c", "user.email=release-test@example.com", "commit", "-m", message)

    def write_file(self, path: str, contents: str) -> None:
        (self.repository / path).parent.mkdir(parents=True, exist_ok=True)
        (self.repository / path).write_text(contents, encoding="utf-8")

    def write_sdks(self, version: str) -> None:
        self.write_file("sdkjava/build.gradle",
                        f"version = providers.gradleProperty('releaseVersion').getOrElse('{version}-SNAPSHOT')\n")
        self.write_file("sdkrust/Cargo.toml", f'[package]\nname = "dex-connectors-sdk"\nversion = "{version}"\n')

    def write_java_package(self, sdk_version: str, directory: str = "connectors/acme") -> None:
        self.write_file(f"{directory}/java/gradle.properties", f"dexConnectorsSdkVersion={sdk_version}\n")

    def write_rust_package(self, sdk_version: str, lock_source: str | None, directory: str = "connectors/acme",
                           manifest_suffix: str = "") -> None:
        self.write_file(f"{directory}/rust/Cargo.toml",
                        '[package]\nname = "dex-connector-acme"\nversion = "0.1.0"\n\n'
                        f'[dependencies]\ndex-connectors-sdk = "={sdk_version}"\n' + manifest_suffix)
        source_line = f'source = "{lock_source}"\n' if lock_source else ""
        self.write_file(f"{directory}/rust/Cargo.lock",
                        f'version = 4\n\n[[package]]\nname = "dex-connectors-sdk"\nversion = "{sdk_version}"\n'
                        + source_line)

    def hold(self, entry: dict[str, str]) -> tuple[str, str] | None:
        return language_publish.SDKReleaseHoldFinder(self.lookup)(entry)

    def reason(self, entry: dict[str, str]) -> str | None:
        hold = self.hold(entry)
        return hold[0] if hold else None

    def test_pending_sdk_release_defers_both_languages(self) -> None:
        self.assertEqual("sdk_release_pending", self.reason(item("acme", "java")))
        self.assertEqual("sdk_release_pending", self.reason(item("acme", "rust")))

    def test_a_missing_sdk_version_that_is_not_the_in_repository_one_is_rejected(self) -> None:
        self.write_java_package("0.1.9")
        self.write_rust_package("0.1.9", lock_source=None)
        self.assertEqual("sdk_requirement_invalid", self.reason(item("acme", "java")))
        self.assertEqual("sdk_requirement_invalid", self.reason(item("acme", "rust")))
        self.assertEqual("sdk_requirement_invalid", self.reason(item("absent", "rust")),
                         "an unreadable requirement is rejected")

    def test_an_sdk_tag_waits_for_its_github_release_and_registry_while_other_languages_enqueue(self) -> None:
        self.git("tag", "sdkjava/v0.1.0")
        self.assertEqual("sdk_release_incomplete", self.reason(item("acme", "java")), "tag only")
        self.lookup.sdk_assets["sdkjava/v0.1.0"] = frozenset({"language-release.json"})
        self.assertEqual("sdk_registry_pending", self.reason(item("acme", "java")), "registry not ready")
        self.lookup.published.add(("java", "0.1.0"))
        self.assertIsNone(self.reason(item("acme", "java")), "fully ready")

        self.lookup.published.clear()
        selection = select([item("acme"), item("acme", "java"), item("acme", "typescript")], 3,
                           project_exists=lambda _language, _package: False, pypi_release_exists=never_on_pypi,
                           sdk_release_hold=language_publish.SDKReleaseHoldFinder(self.lookup))
        self.assertEqual(["acme"], names(selection["github_first"]))
        self.assertEqual(["acme"], names(selection["first"]))
        self.assertEqual([("connectors/acme/java/", "sdk_registry_pending")],
                         [(entry["tag_prefix"], entry["defer_reason"]) for entry in selection["deferred"]])

    def test_each_sdk_tag_is_checked_once_per_run(self) -> None:
        self.git("tag", "sdkjava/v0.1.0")
        self.lookup.mark_ready("java", "0.1.0")
        self.write_java_package("0.1.0", directory="connectors/other")
        finder = language_publish.SDKReleaseHoldFinder(self.lookup)
        self.assertIsNone(finder(item("acme", "java")))
        self.assertIsNone(finder(item("other", "java")))
        self.assertEqual(["sdkjava/v0.1.0"], self.lookup.release_lookups)

    def test_an_sdk_tag_that_main_cannot_reach_is_rejected(self) -> None:
        self.git("checkout", "-q", "-b", "side")
        self.write_file("side.txt", "side\n")
        self.commit("side commit")
        self.git("tag", "sdkjava/v0.1.0")
        self.git("checkout", "-q", "main")
        self.lookup.mark_ready("java", "0.1.0")
        self.assertEqual("sdk_release_not_on_main", self.reason(item("acme", "java")))

    def test_lookup_failures_defer_as_infrastructure_failures(self) -> None:
        with patch.object(self.lookup, "has_tag",
                          side_effect=component_release.GitTagLookupError("cannot read git tag: bad ref")):
            self.assertEqual(("sdk_release_lookup_failure", "cannot read git tag: bad ref"),
                             self.hold(item("acme", "java")))
        self.git("tag", "sdkjava/v0.1.0")
        with patch.object(self.lookup, "release_asset_names", side_effect=RuntimeError("rate limited")):
            reason, detail = self.hold(item("acme", "java"))
        self.assertEqual("sdk_release_lookup_failure", reason)
        self.assertIn("rate limited", detail)
        selection = select([item("acme", "java")], 3, project_exists=lambda _language, _package: False,
                           sdk_release_hold=lambda _entry: ("sdk_release_lookup_failure", "bad ref"))
        self.assertEqual([], selection["rejected"])
        self.assertEqual("sdk_release_lookup_failure", selection["deferred"][0]["defer_reason"])

    def test_rust_waits_for_a_crates_io_lockfile_and_rejects_any_other_source(self) -> None:
        self.git("tag", "sdkrust/v0.1.0")
        self.lookup.mark_ready("rust", "0.1.0")
        self.assertEqual("rust_registry_lock_pending", self.reason(item("acme", "rust")))
        self.write_rust_package("0.1.0", lock_source="registry+https://github.com/rust-lang/crates.io-index")
        self.assertIsNone(self.reason(item("acme", "rust")))
        self.write_rust_package("0.1.0", lock_source="sparse+https://index.crates.io/")
        self.assertIsNone(self.reason(item("acme", "rust")))
        self.write_rust_package("0.1.0", lock_source="registry+https://example.com/index")
        reason, detail = self.hold(item("acme", "rust"))
        self.assertEqual("sdk_requirement_invalid", reason)
        self.assertIn("connectors/acme/rust/Cargo.lock: package[0].source", detail)

    def test_wrong_toml_types_reject_only_that_package(self) -> None:
        self.git("tag", "sdkrust/v0.1.0")
        self.lookup.mark_ready("rust", "0.1.0")
        self.write_rust_package("0.1.0", lock_source=None, directory="connectors/bad-target",
                                manifest_suffix="\n[target]\nbad = false\n")
        self.write_rust_package("0.1.0", lock_source=None, directory="connectors/bad-lock")
        self.write_file("connectors/bad-lock/rust/Cargo.lock", "version = 4\npackage = 1\n")
        sdk_lock_entry = 'version = 4\n\n[[package]]\nname = "dex-connectors-sdk"\nversion = "0.1.0"\n'
        self.write_rust_package("0.1.0", lock_source=None, directory="connectors/array-source")
        self.write_file("connectors/array-source/rust/Cargo.lock", sdk_lock_entry + "source = []\n")
        self.write_rust_package("0.1.0", lock_source=None, directory="connectors/table-source")
        self.write_file("connectors/table-source/rust/Cargo.lock", sdk_lock_entry + 'source = { index = "bad" }\n')
        bad_packages = ["bad-target", "bad-lock", "array-source", "table-source"]
        selection = select([item(name, "rust") for name in bad_packages] + [item("acme", "typescript")], 3,
                           project_exists=lambda _language, _package: False,
                           sdk_release_hold=language_publish.SDKReleaseHoldFinder(self.lookup))
        self.assertEqual(["acme"], names(selection["first"]))
        self.assertEqual(bad_packages, names(selection["rejected"]))
        self.assertEqual({"sdk_requirement_invalid"}, {entry["reject_reason"] for entry in selection["rejected"]})
        self.assertIn("connectors/bad-target/rust/Cargo.toml: target.bad must be a table",
                      self.hold(item("bad-target", "rust"))[1])
        self.assertIn("connectors/bad-lock/rust/Cargo.lock: package must be an array of tables",
                      self.hold(item("bad-lock", "rust"))[1])
        for name in ("array-source", "table-source"):
            self.assertIn(f"connectors/{name}/rust/Cargo.lock: package[0].source must be a string",
                          self.hold(item(name, "rust"))[1])
        output_path = self.repository / "selection-output"
        language_publish.write_selection_outputs(output_path, selection, {"selected": [], "deferred": []})
        self.assertIn("rejected_count=4\n", output_path.read_text(encoding="utf-8"))

    def selection_outputs(self, selection: dict[str, object]) -> dict[str, str]:
        output_path = self.repository / "selection-output"
        output_path.unlink(missing_ok=True)
        language_publish.write_selection_outputs(output_path, selection, {"selected": [], "deferred": []})
        return dict(line.split("=", 1) for line in output_path.read_text(encoding="utf-8").splitlines())

    def test_sdk_lookup_failures_are_counted_until_a_later_run_recovers(self) -> None:
        self.git("tag", "sdkjava/v0.1.0")

        def run_selection() -> dict[str, object]:
            return select([item("acme", "java"), item("acme", "typescript")], 3,
                          project_exists=lambda _language, _package: False,
                          sdk_release_hold=language_publish.SDKReleaseHoldFinder(self.lookup))

        self.lookup.sdk_assets["sdkjava/v0.1.0"] = frozenset({"language-release.json"})
        with patch.object(self.lookup, "is_language_sdk_published", side_effect=ValueError("HTTP 403")):
            failing = run_selection()
        self.assertEqual([("connectors/acme/java/", "sdk_release_lookup_failure")],
                         [(entry["tag_prefix"], entry["defer_reason"]) for entry in failing["deferred"]])
        self.assertEqual(["acme"], names(failing["first"]), "other languages still enqueue")
        self.assertEqual(("0", "1"), (self.selection_outputs(failing)["rejected_count"],
                                      self.selection_outputs(failing)["sdk_lookup_failure_count"]))

        waiting = run_selection()
        self.assertEqual("sdk_registry_pending", waiting["deferred"][0]["defer_reason"])
        self.assertEqual("0", self.selection_outputs(waiting)["sdk_lookup_failure_count"],
                         "an SDK that is not ready yet keeps the run green")

        self.lookup.mark_ready("java", "0.1.0")
        recovered = run_selection()
        self.assertEqual([], recovered["deferred"])
        self.assertEqual(["acme", "acme"], names(recovered["first"]))
        self.assertEqual("0", self.selection_outputs(recovered)["sdk_lookup_failure_count"])

    def test_an_sdk_tag_whose_object_is_missing_is_a_lookup_failure(self) -> None:
        (self.repository / ".git/refs/tags/sdkjava").mkdir(parents=True)
        (self.repository / ".git/refs/tags/sdkjava/v0.1.0").write_text("1" * 40 + "\n", encoding="utf-8")
        self.lookup.mark_ready("java", "0.1.0")
        with self.assertRaisesRegex(component_release.GitTagLookupError,
                                    "cannot check whether main reaches sdkjava/v0.1.0: fatal"):
            self.lookup.is_tag_reachable_from_main("sdkjava/v0.1.0")
        reason, detail = self.hold(item("acme", "java"))
        self.assertEqual("sdk_release_lookup_failure", reason)
        self.assertIn("fatal", detail)

    def test_a_tagged_repair_reads_the_package_at_its_language_tag(self) -> None:
        self.git("tag", "sdkjava/v0.1.0")
        self.lookup.mark_ready("java", "0.1.0")
        self.git("tag", "connectors/acme/java/v0.1.0")
        # The working tree moved on to the next, unreleased SDK version.
        self.write_sdks("0.2.0")
        self.write_java_package("0.2.0")
        self.commit("require the next SDK")
        self.assertIsNone(self.reason(item("acme", "java")), "the tagged source requires the released SDK")
        next_version = dict(item("acme", "java"), version="v0.2.0")
        self.assertEqual("sdk_release_pending", self.reason(next_version), "an untagged version reads the checkout")

    def test_a_tagged_repair_is_rejected_when_its_tagged_source_requires_a_missing_sdk(self) -> None:
        self.write_rust_package("0.3.0", lock_source="registry+https://github.com/rust-lang/crates.io-index")
        self.commit("require an SDK that is never released")
        self.git("tag", "connectors/acme/rust/v0.1.0")
        self.git("tag", "sdkrust/v0.1.0")
        self.lookup.mark_ready("rust", "0.1.0")
        self.write_rust_package("0.1.0", lock_source="registry+https://github.com/rust-lang/crates.io-index")
        self.commit("require the released SDK")
        self.assertEqual("sdk_requirement_invalid", self.reason(item("acme", "rust")))
        self.assertIsNone(self.reason(dict(item("acme", "rust"), version="v0.2.0")))

    def test_pending_compares_with_the_planned_checkout_sdk_version(self) -> None:
        self.git("tag", "connectors/acme/java/v0.1.0")
        self.write_sdks("0.2.0")
        self.commit("main moves past the never-released 0.1.0 SDK")
        self.assertEqual("sdk_requirement_invalid", self.reason(item("acme", "java")),
                         "a historical SDK version main moved past never stays pending")

    def test_a_tagged_rust_repair_with_a_path_lock_is_rejected_with_its_recovery(self) -> None:
        self.git("tag", "connectors/acme/rust/v0.1.0")
        # No SDK release can fix the tagged lockfile, so the rejection precedes every SDK wait.
        reason, detail = self.hold(item("acme", "rust"))
        self.assertEqual("rust_tagged_path_lock", reason, "the SDK tag does not exist yet")
        self.assertIn("release a new connector version", detail)
        self.git("tag", "sdkrust/v0.1.0")
        self.assertEqual("rust_tagged_path_lock", self.reason(item("acme", "rust")), "the SDK release is incomplete")
        self.lookup.mark_ready("rust", "0.1.0")
        self.write_rust_package("0.1.0", lock_source="registry+https://github.com/rust-lang/crates.io-index")
        self.commit("migrate the lockfile on main")
        reason, detail = self.hold(item("acme", "rust"))
        self.assertEqual("rust_tagged_path_lock", reason)
        self.assertIn("release a new connector version", detail)


class PyPIReleaseLookupTests(unittest.TestCase):
    def test_requires_both_wheel_and_sdist(self) -> None:
        urls = []

        def read(url, _description):
            urls.append(url)
            return {"urls": [{"packagetype": "bdist_wheel"}]}

        self.assertFalse(language_publish.has_pypi_release_files("dex-connector-acme", "v0.1.0", read=read))
        self.assertEqual(["https://pypi.org/pypi/dex-connector-acme/0.1.0/json"], urls)
        self.assertTrue(language_publish.has_pypi_release_files(
            "dex-connector-acme", "v0.1.0",
            read=lambda _url, _description: {"urls": [{"packagetype": "bdist_wheel"}, {"packagetype": "sdist"}]}))
        self.assertFalse(language_publish.has_pypi_release_files(
            "dex-connector-acme", "v0.1.0", read=lambda _url, _description: None))

    def test_catalog_tags_check_only_the_latest_completed_python_release(self) -> None:
        checked = []

        def release_exists(package, version):
            checked.append((package, version))
            if package == "dex-connector-broken":
                raise RuntimeError("PyPI unavailable")
            return package == "dex-connector-published"

        completed = {"connectors/published/python/v0.1.0", "connectors/published/python/v0.10.0",
                     "connectors/published/python/v0.9.0", "connectors/pending/python/v0.1.0",
                     "connectors/broken/python/v0.1.0", "connectors/npm/typescript/v0.1.0"}
        published = language_publish.pypi_published_language_tags(
            [item("published"), item("pending"), item("broken"), item("npm", "typescript"), item("unreleased")],
            completed, release_exists=release_exists)
        self.assertEqual({"connectors/published/python/v0.10.0"}, published)
        self.assertEqual([("dex-connector-published", "v0.10.0"), ("dex-connector-pending", "v0.1.0"),
                          ("dex-connector-broken", "v0.1.0")], checked)


class ReleaseNotesTests(unittest.TestCase):
    def pending_block(self) -> str:
        return language_publish.pending_pypi_notes_block(
            "superdurable/dex-connectors-library", "connectors/calendly/python/v0.1.0", "dex-connector-calendly",
            "v0.1.0", "connectors/calendly", "dex_connector_calendly-0.1.0-py3-none-any.whl")

    def test_pending_block_gives_version_pinned_github_installs(self) -> None:
        block = self.pending_block()
        self.assertIn("pip install https://github.com/superdurable/dex-connectors-library/releases/download/"
                      "connectors%2Fcalendly%2Fpython%2Fv0.1.0/dex_connector_calendly-0.1.0-py3-none-any.whl", block)
        self.assertIn('pip install "dex-connector-calendly @ git+https://github.com/superdurable/dex-connectors-library'
                      '@connectors/calendly/python/v0.1.0#subdirectory=connectors/calendly/python"', block)
        self.assertIn("If `pip install dex-connector-calendly==0.1.0` cannot find this version yet", block)
        self.assertTrue(block.startswith(language_publish.PENDING_PYPI_NOTES_START))

    def test_pending_block_is_idempotent_and_replaced_after_upload(self) -> None:
        notes = "## Breaking Changes\n\nNone.\n\n## Changes\n\n- [Add Calendly](https://example.com/1)\n"
        pending = language_publish.add_pending_pypi_notes(notes, self.pending_block())
        self.assertEqual(pending, language_publish.add_pending_pypi_notes(pending, self.pending_block()))
        self.assertEqual(1, pending.count(language_publish.PENDING_PYPI_NOTES_START))
        published = language_publish.published_pypi_notes(pending, "dex-connector-calendly", "v0.1.0")
        self.assertNotIn("pypi-upload-pending", published)
        self.assertNotIn("git+https://", published)
        self.assertTrue(published.startswith(notes))
        self.assertTrue(published.endswith("## Install\n\n```sh\npip install dex-connector-calendly==0.1.0\n```\n"))
        self.assertEqual(published, language_publish.published_pypi_notes(published, "dex-connector-calendly", "v0.1.0"))

    def test_published_notes_leave_notes_without_pending_block_unchanged(self) -> None:
        notes = "## Changes\n\n- Something.\n"
        self.assertEqual(notes, language_publish.published_pypi_notes(notes, "dex-connector-calendly", "v0.1.0"))

    def test_rejects_unterminated_pending_block(self) -> None:
        with self.assertRaisesRegex(ValueError, "unterminated"):
            language_publish.published_pypi_notes(
                "notes\n" + language_publish.PENDING_PYPI_NOTES_START + "\n", "dex-connector-calendly", "v0.1.0")


class VerifyReleaseArchivesTests(unittest.TestCase):
    package = "dex-connector-calendly"
    release_tag = "connectors/calendly/python/v0.1.0"
    wheel = "dex_connector_calendly-0.1.0-py3-none-any.whl"
    sdist = "dex_connector_calendly-0.1.0.tar.gz"

    source_sha = "1" * 40
    _omitted = object()

    def write_release(self, directory: Path, source_sha: object = _omitted) -> None:
        digests = {}
        for name, contents in ((self.wheel, b"wheel bytes"), (self.sdist, b"sdist bytes")):
            (directory / name).write_bytes(contents)
            digests[name] = hashlib.sha256(contents).hexdigest()
            (directory / f"{name}.sha256").write_text(f"{digests[name]}  {name}\n", encoding="utf-8")
        document = {"language": "python", "package": self.package, "version": "v0.1.0",
                    "tag": self.release_tag, "sourceSha": self.source_sha, "artifacts": digests}
        if source_sha is None:
            del document["sourceSha"]
        elif source_sha is not self._omitted:
            document["sourceSha"] = source_sha
        manifest = json.dumps(document).encode("utf-8")
        (directory / "language-release.json").write_bytes(manifest)
        (directory / "language-release.json.sha256").write_text(
            f"{hashlib.sha256(manifest).hexdigest()}  language-release.json\n", encoding="utf-8")

    def verify(self, directory: Path, version: str = "v0.1.0", source_sha: str = source_sha) -> list[Path]:
        return language_publish.verify_release_archives(directory, self.release_tag, self.package, version,
                                                        source_sha)

    def test_binds_the_manifest_source_to_the_tag_commit(self) -> None:
        for manifest_source_sha, message in ((None, "sourceSha must be a full commit SHA"),
                                             ("abc", "sourceSha must be a full commit SHA"),
                                             ("2" * 40, "differs from tag commit")):
            with self.subTest(manifest_source_sha=manifest_source_sha), tempfile.TemporaryDirectory() as temporary:
                directory = Path(temporary)
                self.write_release(directory, manifest_source_sha)
                with self.assertRaisesRegex(ValueError, message):
                    self.verify(directory)
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            self.write_release(directory)
            # A tag moved after release peels to a different commit than the recorded source.
            with self.assertRaisesRegex(ValueError, "differs from tag commit"):
                self.verify(directory, source_sha="3" * 40)
            with self.assertRaisesRegex(ValueError, "expected source SHA"):
                self.verify(directory, source_sha="")

    def test_returns_wheel_and_sdist_that_match_the_release_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            self.write_release(directory)
            self.assertEqual([directory / self.wheel, directory / self.sdist], self.verify(directory))

    def test_rejects_changed_archive_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            self.write_release(directory)
            (directory / self.wheel).write_bytes(b"rebuilt wheel")
            with self.assertRaisesRegex(ValueError, "SHA-256 differs"):
                self.verify(directory)

    def test_rejects_changed_manifest_identity_or_digest_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            self.write_release(directory)
            with self.assertRaisesRegex(ValueError, "identity"):
                self.verify(directory, "v0.2.0")
            (directory / "language-release.json.sha256").write_text("0  language-release.json\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "language-release.json.sha256"):
                self.verify(directory)

    def test_rejects_unexpected_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            self.write_release(directory)
            (directory / "language-release.complete").write_text(self.release_tag, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "differs from the release manifest"):
                self.verify(directory)

    def test_pending_upload_downloads_skip_connector_release_assets(self) -> None:
        workflow = (Path(__file__).resolve().parents[2] / ".github/workflows/release-pending-pypi.yml").read_text(
            encoding="utf-8")
        upload_job = workflow.split("\n  upload-pending-pypi:\n", 1)[1].split("\n\n  ", 1)[0]
        download = upload_job.split("gh release download", 1)[1].split("python3", 1)[0]
        patterns = re.findall(r"--pattern '([^']+)'", download)
        self.assertTrue(patterns)
        with tempfile.TemporaryDirectory() as temporary, tempfile.TemporaryDirectory() as downloaded:
            release = Path(temporary)
            self.write_release(release)
            for name in ("connector-release.json", "connector-release.json.sha256", "connector-ui.tgz",
                         "connector-ui.tgz.sha256", "language-release.complete"):
                (release / name).write_text(name, encoding="utf-8")
            for asset in release.iterdir():
                if any(fnmatch.fnmatchcase(asset.name, pattern) for pattern in patterns):
                    (Path(downloaded) / asset.name).write_bytes(asset.read_bytes())
            self.assertEqual([Path(downloaded) / self.wheel, Path(downloaded) / self.sdist],
                             self.verify(Path(downloaded)))


class ReleaseMutationTests(unittest.TestCase):
    built = "a" * 40
    trusted = "b" * 40

    def test_complete_release_is_never_modified_even_by_a_stale_build(self) -> None:
        self.assertEqual("complete", language_publish.release_mutation_state(
            ["x.whl", "language-release.complete"], self.built, self.trusted, "c" * 40))

    def test_rejects_stale_build_or_moved_tag_before_repair(self) -> None:
        with self.assertRaisesRegex(ValueError, "stale publish job"):
            language_publish.release_mutation_state(["x.whl"], self.built, self.trusted, "")
        with self.assertRaisesRegex(ValueError, "remote tag commit"):
            language_publish.release_mutation_state(None, self.trusted, self.trusted, "c" * 40)
        self.assertEqual("absent", language_publish.release_mutation_state(None, self.trusted, self.trusted, ""))
        self.assertEqual("incomplete", language_publish.release_mutation_state(
            ["x.whl"], self.trusted, self.trusted, self.trusted))

    def test_existing_archives_must_equal_rebuilt_archives(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            existing, dist = Path(temporary) / "existing", Path(temporary) / "dist"
            existing.mkdir()
            dist.mkdir()
            (existing / "a.whl").write_bytes(b"same")
            (dist / "a.whl").write_bytes(b"same")
            language_publish.verify_existing_archives(existing, dist)
            (dist / "a.whl").write_bytes(b"rebuilt")
            with self.assertRaisesRegex(ValueError, "different a.whl"):
                language_publish.verify_existing_archives(existing, dist)
            (dist / "a.whl").write_bytes(b"same")
            (existing / "b.tar.gz").write_bytes(b"other")
            with self.assertRaisesRegex(ValueError, "did not produce"):
                language_publish.verify_existing_archives(existing, dist)


class RegistryLookupTests(unittest.TestCase):
    def test_java_and_rust_projects_resolve_on_maven_central_and_crates_io(self) -> None:
        with patch.object(language_publish, "has_registry_url", return_value=True) as lookup:
            self.assertTrue(language_publish.has_registry_project("java", "io.superdurable:dex-connector-slack"))
            self.assertTrue(language_publish.has_registry_project("rust", "dex-connector-slack"))
        self.assertEqual([
            "https://repo1.maven.org/maven2/io/superdurable/dex-connector-slack/maven-metadata.xml",
            "https://crates.io/api/v1/crates/dex-connector-slack",
        ], [call.args[0] for call in lookup.call_args_list])
        with self.assertRaisesRegex(ValueError, "groupId:artifactId"):
            language_publish.has_registry_project("java", "dex-connector-slack")
        with patch.object(language_publish, "has_registry_url", return_value=False) as lookup:
            self.assertFalse(language_publish.has_registry_version("java", "io.superdurable:dex-connector-slack", "v0.1.0"))
            self.assertFalse(language_publish.has_registry_version("rust", "dex-connector-slack", "v0.1.0-rc.1"))
        self.assertEqual([
            "https://repo1.maven.org/maven2/io/superdurable/dex-connector-slack/0.1.0/dex-connector-slack-0.1.0.pom",
            "https://crates.io/api/v1/crates/dex-connector-slack/0.1.0-rc.1",
        ], [call.args[0] for call in lookup.call_args_list])
        with self.assertRaisesRegex(ValueError, "supports Java and Rust"):
            language_publish.has_registry_version("python", "dex-connector-slack", "v0.1.0")

    def test_java_and_rust_first_releases_publish_without_a_github_first_release(self) -> None:
        selection = select([item("slack", "java"), item("gmail", "rust")], 0,
                           project_exists=lambda _language, _package: False,
                           pypi_release_exists=lambda _package, _version: False,
                           sdk_release_hold=lambda _item: None)
        self.assertEqual(["slack", "gmail"], names(selection["first"]))
        self.assertEqual([], selection["github_first"])
        self.assertEqual(("connectors/slack", "java", "v0.1.0"),
                         language_publish.split_connector_language_tag("connectors/slack/java/v0.1.0"))
        self.assertEqual(("connectors/google/gmail", "rust", "v0.2.0"),
                         language_publish.split_connector_language_tag("connectors/google/gmail/rust/v0.2.0"))

    def test_retries_a_registry_5xx_before_treating_404_as_absent(self) -> None:
        responses = [urllib.error.HTTPError("https://pypi.org", 503, "busy", {}, None),
                     urllib.error.HTTPError("https://pypi.org", 404, "missing", {}, None)]
        delays = []
        with patch.object(language_publish.urllib.request, "urlopen", side_effect=responses):
            self.assertFalse(language_publish.has_registry_url("https://pypi.org/project", "project", sleep=delays.append))
        for response in responses:
            response.close()
        self.assertEqual([1], delays)

    def test_reads_completed_language_tags_from_one_inventory(self) -> None:
        inventory = {"connectors/one/python/v0.1.0": ["language-release.complete"],
                     "connectors/two/python/v0.1.0": ["language-release.json"]}
        with patch.object(language_publish, "release_inventory", return_value=inventory) as fetch:
            self.assertEqual({"connectors/one/python/v0.1.0"}, language_publish.list_completed_language_tags())
        fetch.assert_called_once_with()

    def test_writes_completed_go_and_language_tags_from_one_inventory(self) -> None:
        inventory = {"connectors/one/go/v0.1.0": ["connector-release.complete"],
                     "connectors/two/go/v0.1.0": ["connector-release.json"],
                     "connectors/one/python/v0.1.0": ["language-release.complete"]}
        with tempfile.TemporaryDirectory() as temporary:
            go_output = Path(temporary) / "completed-go-tags"
            language_output = Path(temporary) / "completed-language-tags"
            arguments = ["language_publish.py", "completed-language-tags", "--output", str(language_output),
                         "--go-output", str(go_output)]
            with patch.object(language_publish, "release_inventory", return_value=inventory) as fetch, \
                 patch.object(language_publish.sys, "argv", arguments):
                self.assertEqual(0, language_publish.main())
            fetch.assert_called_once_with()
            self.assertEqual("connectors/one/go/v0.1.0\n", go_output.read_text(encoding="utf-8"))
            self.assertEqual("connectors/one/python/v0.1.0\n", language_output.read_text(encoding="utf-8"))

    def test_release_inventory_failure_retains_pending_go_matrix(self) -> None:
        workflow = (Path(__file__).resolve().parents[2] / ".github/workflows/release-connector.yml").read_text()
        inventory_step = workflow.split("      - name: Resolve release inventory once for planning and release jobs\n", 1)[1]
        self.assertIn("continue-on-error: true", inventory_step.split("      - name:", 1)[0])
        self.assertIn('printf \'{"_inventory_unavailable":true}', inventory_step)
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            matrix_output = directory / "matrix"
            github_output = directory / "output"
            matrix_output.write_text("matrix=" + json.dumps({"include": [go_item("acme", "first_release")]})
                                     + "\ncount=1\n"
                                     + "language_matrix=" + json.dumps({"include": [item("acme")]}) + "\n", encoding="utf-8")
            arguments = ["language_publish.py", "select", "--matrix-output", str(matrix_output),
                         "--github-output", str(github_output), "--first-publish-limit", "3"]
            with patch.object(language_publish, "list_completed_language_tags", side_effect=RuntimeError("rate limited")), \
                 patch.object(language_publish, "list_completed_go_tags", side_effect=RuntimeError("rate limited")), \
                 patch.object(language_publish.sys, "argv", arguments), \
                 patch.dict(os.environ, {"LANGUAGE_SELECTION_PATH": str(directory / "selection.json")}):
                self.assertEqual(0, language_publish.main())
            output = github_output.read_text(encoding="utf-8")
            self.assertIn("count=1\n", output)
            self.assertIn("deferred_count=1\n", output)
            selection = json.loads((directory / "selection.json").read_text(encoding="utf-8"))
            self.assertEqual("release_inventory_unavailable", selection["deferred"][0]["defer_reason"])

    def test_unavailable_inventory_marker_defers_languages(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            inventory_path = Path(temporary) / "inventory.json"
            inventory_path.write_text('{"_inventory_unavailable":true}')
            with patch.dict(os.environ, {"GH_RELEASE_INVENTORY_PATH": str(inventory_path)}):
                with self.assertRaisesRegex(RuntimeError, "inventory is unavailable"):
                    language_publish.list_completed_language_tags()

    def test_project_limit_artifact_lookup_paginates(self) -> None:
        attempts = []

        def fetch(url):
            attempts.append(url)
            if len(attempts) == 1:
                return {"artifacts": [{"name": "another-artifact"}]}, '<https://api.github.com/next>; rel="next"'
            return {"artifacts": [{"name": "pypi-project-limit-42"}]}, ""

        self.assertTrue(language_publish.has_run_project_limit_artifact(
            "superdurable/dex-connectors-library", "42", fetch=fetch))
        self.assertEqual("https://api.github.com/next", attempts[1])


class PublishCandidateTests(unittest.TestCase):
    def test_uploads_the_packaged_crate_with_its_registry_metadata(self) -> None:
        package = "dex-connector-chat"
        version = "0.1.0-rc.1"
        manifest = b"""[package]
name = "dex-connector-chat"
version = "0.1.0-rc.1"
readme = "README.md"
license = "MIT"

[dependencies]
dex-connectors-sdk = "=0.1.0"

[target.'cfg(unix)'.dev-dependencies]
renamed = { package = "original", version = "1.2", default-features = false }
"""
        with tempfile.TemporaryDirectory() as temporary_directory:
            asset = Path(temporary_directory) / f"{package}-{version}.crate"
            with tarfile.open(asset, "w:gz") as archive:
                for file_name, contents in (("Cargo.toml", manifest), ("README.md", b"# Chat")):
                    entry = tarfile.TarInfo(f"{package}-{version}/{file_name}")
                    entry.size = len(contents)
                    archive.addfile(entry, BytesIO(contents))
            with patch.dict(os.environ, {"CRATES_IO_TOKEN": "test-token"}), \
                    patch.object(language_publish, "registry_publish_request", return_value=b"{}") as upload:
                language_publish.publish_crate_package(asset, package, version)
            host, method, path, authorization, content_type, upload_body = upload.call_args.args
            self.assertEqual((host, method, path, authorization, content_type),
                             ("crates.io", "PUT", "/api/v1/crates/new", "test-token", "application/octet-stream"))
            metadata_length = struct.unpack_from("<I", upload_body)[0]
            metadata = json.loads(upload_body[4:4 + metadata_length])
            crate_length = struct.unpack_from("<I", upload_body, 4 + metadata_length)[0]
            self.assertEqual(crate_length, asset.stat().st_size)
            self.assertEqual(upload_body[8 + metadata_length:], asset.read_bytes())
            self.assertEqual((metadata["name"], metadata["vers"], metadata["readme"]), (package, version, "# Chat"))
            self.assertEqual(metadata["deps"][0]["version_req"], "=0.1.0")
            self.assertEqual(metadata["deps"][1], {
                "name": "original", "version_req": "1.2", "features": [], "optional": False,
                "default_features": False, "target": "cfg(unix)", "kind": "dev",
                "registry": None, "explicit_name_in_toml": "renamed",
            })

    def test_crate_publication_explains_unsupported_dependencies_and_features(self) -> None:
        package, version = "dex-connector-chat", "0.1.0"
        for manifest_tail, error in (
            ('[dependencies]\nhelper = { path = "../helper" }', "dependency helper must declare a version"),
            ('[dependencies]\nhelper = { version = "1", optional = true }\n[features]\nextra = ["dep:helper"]',
             "feature extra uses unsupported dep: syntax"),
        ):
            with self.subTest(error=error), tempfile.TemporaryDirectory() as temporary_directory:
                asset = Path(temporary_directory) / f"{package}-{version}.crate"
                contents = (f'[package]\nname = "{package}"\nversion = "{version}"\n' + manifest_tail).encode()
                with tarfile.open(asset, "w:gz") as archive:
                    entry = tarfile.TarInfo(f"{package}-{version}/Cargo.toml")
                    entry.size = len(contents)
                    archive.addfile(entry, BytesIO(contents))
                with self.assertRaisesRegex(ValueError, error):
                    language_publish.crate_publish_metadata(asset, package, version)

    def test_maven_checks_pom_identity_dependencies_and_scm(self) -> None:
        package = "io.superdurable:dex-connector-chat"
        version = "0.1.0-rc.1"
        repository = "https://github.com/superdurable/dex-connectors-library"
        valid_pom = f"""<project xmlns="http://maven.apache.org/POM/4.0.0">
          <modelVersion>4.0.0</modelVersion>
          <groupId>io.superdurable</groupId><artifactId>dex-connector-chat</artifactId><version>{version}</version>
          <dependencies><dependency>
            <groupId>io.superdurable</groupId><artifactId>dex-connectors-sdk</artifactId><version>0.1.0</version>
            <scope>runtime</scope>
          </dependency></dependencies>
          <scm><url>{repository}</url><connection>scm:git:{repository}.git</connection>
            <developerConnection>scm:git:ssh://git@github.com/superdurable/dex-connectors-library.git</developerConnection>
          </scm>
        </project>"""
        with tempfile.TemporaryDirectory() as temporary_directory:
            metadata = Path(temporary_directory)
            pom = metadata / f"dex-connector-chat-{version}.pom"
            javadoc = metadata / f"dex-connector-chat-{version}-javadoc.jar"
            with zipfile.ZipFile(javadoc, "w") as archive:
                archive.writestr("index.html", "Javadoc")
            (metadata / "gradle.properties").write_text("dexConnectorsSdkVersion=0.1.0\n")
            pom.write_text(valid_pom)
            self.assertEqual(language_publish.verify_maven_publication(package, version, metadata, metadata),
                             [pom, javadoc])
            for source, replacement, error in (
                ("<artifactId>dex-connector-chat", "<artifactId>other", "POM identity"),
                ("<version>0.1.0</version>", "<version>0.2.0</version>", "match dexConnectorsSdkVersion"),
                ("<artifactId>dex-connectors-sdk", "<artifactId>other-sdk", "missing the Connector SDK"),
                ("<scope>runtime", "<scope>system", "published coordinates"),
                (f"<url>{repository}", "<url>https://github.com/other/repository", "POM SCM"),
                (f"scm:git:{repository}", "scm:git:https://github.com/other/repository", "POM SCM"),
            ):
                with self.subTest(error=error, replacement=replacement):
                    pom.write_text(valid_pom.replace(source, replacement, 1))
                    with self.assertRaisesRegex(ValueError, error):
                        language_publish.verify_maven_publication(package, version, metadata, metadata)

    def test_stable_maven_upload_passes_all_verified_artifacts_to_the_signer(self) -> None:
        package, version = "io.superdurable:dex-connector-chat", "0.1.0"
        dist, metadata, component = Path("/dist"), Path("/metadata"), Path("/component")
        jars = [dist / f"dex-connector-chat-{version}{suffix}.jar" for suffix in ("-sources", "")]
        maven_files = [metadata / f"dex-connector-chat-{version}{suffix}" for suffix in (".pom", "-javadoc.jar")]
        with patch("script.release.component_release.verify_language_artifacts") as verify, \
                patch.object(language_publish, "verify_maven_publication", return_value=maven_files) as verify_maven, \
                patch.object(language_publish, "has_registry_version", return_value=False) as state, \
                patch.object(language_publish, "publish_maven_package") as upload:
            language_publish.publish_registry_package("java", package, "v" + version, dist, metadata, component, False)
        verify.assert_called_once_with("java", package, "v" + version, jars)
        verify_maven.assert_called_once_with(package, version, metadata, component)
        state.assert_called_once()
        upload.assert_called_once_with(package, version, [*jars, *maven_files])

    def test_candidate_upload_jobs_use_only_trusted_publisher(self) -> None:
        path = Path(__file__).resolve().parents[2] / ".github/workflows/release-candidate.yml"
        _, publication = path.read_text().split("\n  publish-language:\n")
        self.assertIn("publish-language-candidate --language java", publication)
        self.assertIn("publish-language-candidate --language rust", publication)
        self.assertNotIn("./gradlew", publication)
        self.assertNotIn("cargo publish", publication)

    def test_stable_upload_jobs_use_only_trusted_publisher(self) -> None:
        path = Path(__file__).resolve().parents[2] / ".github/workflows/release-connector.yml"
        build, publication = path.read_text().split("\n  publish-language:\n")
        self.assertIn("publish-registry-package --language java", publication)
        self.assertIn("publish-registry-package --language rust", publication)
        self.assertIn("verify-maven-publication", build)
        self.assertNotIn("./gradlew", publication)
        self.assertNotIn("cargo publish", publication)
        for secret in ("MAVEN_CENTRAL_USERNAME", "MAVEN_CENTRAL_PASSWORD", "GPG_SECRET_KEY", "CRATES_IO_TOKEN"):
            self.assertNotIn(f"secrets.{secret}", build)


class PublishPypiTests(unittest.TestCase):
    def test_project_creation_limit_defers_after_bounded_retries(self) -> None:
        attempts = []
        delays = []

        def run(command, **_kwargs):
            attempts.append(command)
            return subprocess.CompletedProcess(command, 1, "", "429 Too many new projects created")

        status = language_publish.publish_pypi(["wheel.whl"], delays=(1, 2), run=run, sleep=delays.append)
        self.assertEqual("deferred", status)
        self.assertEqual(3, len(attempts))
        self.assertEqual([1, 2], delays)

    def test_real_upload_error_fails_without_retry(self) -> None:
        calls = []

        def run(command, **_kwargs):
            calls.append(command)
            return subprocess.CompletedProcess(command, 1, "", "403 invalid credentials")

        with self.assertRaisesRegex(RuntimeError, "403 invalid credentials"):
            language_publish.publish_pypi(["wheel.whl"], delays=(1,), run=run, sleep=lambda _: None)
        self.assertEqual(1, len(calls))

    def test_success_after_limit_retry(self) -> None:
        responses = iter((subprocess.CompletedProcess([], 1, "", "429 Too many new projects created"),
                          subprocess.CompletedProcess([], 0, "uploaded", "")))
        self.assertEqual("published", language_publish.publish_pypi(["wheel.whl"], delays=(1,),
                                                                  run=lambda *_args, **_kwargs: next(responses),
                                                                  sleep=lambda _: None))


class SummaryTests(unittest.TestCase):
    def test_reports_published_deferred_and_missing_results(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "release-result.json").write_text(json.dumps({
                "tag": "connectors/published/python/v0.1.0", "status": "published"}), encoding="utf-8")
            (directory / "throttled").mkdir()
            (directory / "throttled" / "release-result.json").write_text(json.dumps({
                "tag": "connectors/throttled/python/v0.1.0", "status": "deferred",
                "reason": "project_creation_limit"}), encoding="utf-8")
            capped = item("capped")
            capped["defer_reason"] = "first_publish_cap"
            summary = language_publish.summarize(
                [item("published"), item("throttled"), item("missing")], directory, [capped])
        self.assertEqual(["connectors/published/python/v0.1.0"], summary["published"])
        self.assertEqual(["connectors/capped/python/v0.1.0", "connectors/throttled/python/v0.1.0"], summary["deferred"])
        self.assertEqual({"connectors/capped/python/v0.1.0": "first_publish_cap",
                          "connectors/throttled/python/v0.1.0": "project_creation_limit"}, summary["deferred_reasons"])
        self.assertEqual(["connectors/missing/python/v0.1.0"], summary["failed"])
        self.assertEqual(3, summary["pending_count"])

    def test_reports_github_releases_whose_pypi_upload_is_pending(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            for name, status, reason in (("github-first", "pypi_pending", "github_first_release"),
                                         ("uploaded", "published", ""),
                                         ("throttled", "pypi_pending", "project_creation_limit")):
                (directory / name).mkdir()
                (directory / name / "release-result.json").write_text(json.dumps({
                    "tag": tag(name), "status": status, "reason": reason}), encoding="utf-8")
            capped = item("capped")
            capped.update(defer_reason="first_publish_cap", github_released=True)
            uploaded, throttled = item("uploaded"), item("throttled")
            uploaded["github_released"] = throttled["github_released"] = True
            summary = language_publish.summarize(
                [item("github-first"), uploaded, throttled], directory, [capped])
            summary_path = directory / "summary.md"
            language_publish.write_step_summary(summary_path, summary)
            step_summary = summary_path.read_text(encoding="utf-8")
        self.assertEqual([tag("uploaded")], summary["published"])
        self.assertEqual([tag("capped"), tag("github-first"), tag("throttled")], summary["pypi_pending"])
        self.assertEqual({tag("capped"): "first_publish_cap", tag("github-first"): "github_first_release",
                          tag("throttled"): "project_creation_limit"}, summary["pypi_pending_reasons"])
        self.assertEqual([], summary["deferred"])
        self.assertEqual(3, summary["pending_count"])
        self.assertIn(f"- pypi_pending: 3 — {tag('capped')} (first_publish_cap)", step_summary)
        self.assertIn("- deferred: 0 — none", step_summary)


class WorkflowTests(unittest.TestCase):
    workflow = (Path(__file__).resolve().parents[2] / ".github/workflows/release-connector.yml").read_text(
        encoding="utf-8")
    pending_workflow = (Path(__file__).resolve().parents[2] / ".github/workflows/release-pending-pypi.yml").read_text(
        encoding="utf-8")

    def job(self, name: str) -> str:
        return self.workflow.split(f"\n  {name}:\n", 1)[1].split("\n\n  ", 1)[0]

    def test_pypi_only_upload_reuses_github_release_bytes(self) -> None:
        upload_job = self.pending_workflow.split("\n  upload-pending-pypi:\n", 1)[1]
        self.assertIn("gh release download", upload_job)
        self.assertIn("verify-release-archives", upload_job)
        self.assertIn("verify-language-artifacts", upload_job)
        self.assertIn("--require-all --wait-seconds 120", upload_job)
        for rebuild_marker in ("uv build", "language-manifest", "--clobber", "component_release.py notes",
                               "language-release.complete"):
            self.assertNotIn(rebuild_marker, upload_job)
        self.assertIn("max-parallel: 1", upload_job)

    def test_pending_pypi_has_separate_workflow_concurrency(self) -> None:
        self.assertIn("group: release-connectors-and-catalog", self.workflow)
        self.assertIn("group: release-pending-pypi", self.pending_workflow)
        self.assertNotIn("upload-pending-pypi:", self.workflow)
        self.assertIn("select-pending-pypi", self.pending_workflow)
        self.assertIn("--skip-pending-pypi", self.job("plan"))
        self.assertIn("cron: '43 * * * *'", self.pending_workflow)
        self.assertIn("--pending-upload-directory", self.pending_workflow)

    def test_new_release_jobs_gate_the_summary_and_catalog(self) -> None:
        for job in ("summarize-language", "build-catalog"):
            needs = self.job(job).split("needs: [", 1)[1].split("]", 1)[0]
            self.assertIn("publish-language-github-first", needs)
            self.assertNotIn("upload-pending-pypi", needs)
        catalog_job = self.job("build-catalog")
        self.assertIn("needs.plan.outputs.github_first_count == '0'", catalog_job)
        self.assertNotIn("needs.upload-pending-pypi.result", catalog_job)
        self.assertIn("--pypi-published-language-tags", catalog_job)

    def test_github_first_release_writes_completion_marker_with_pending_notes(self) -> None:
        publish_steps = self.job("publish-language")
        self.assertIn("pending-pypi-notes", publish_steps)
        create_step = publish_steps.split("      - name: Create or repair language release\n", 1)[1].split("      - name:", 1)[0]
        complete_step = publish_steps.split("      - name: Mark language release complete\n", 1)[1].split("      - name:", 1)[0]
        for step in (create_step, complete_step):
            self.assertIn("if: steps.state.outputs.release_required == 'true' && "
                          "steps.guard.outputs.release_state != 'complete'\n", step)
        self.assertIn("matrix: ${{ fromJSON(needs.plan.outputs.github_first_matrix) }}",
                      self.job("publish-language-github-first"))

    def test_release_result_reports_pypi_pending_after_github_completion(self) -> None:
        step = self.job("publish-language").split("      - name: Record language release result\n", 1)[1].split(
            "      - uses:", 1)[0]
        script = textwrap.dedent(step.split("        run: |\n", 1)[1])
        cases = (
            ({"PYPI_STATUS": "deferred", "PYPI_DEFERRED_REASON": "github_first_release", "COMPLETE_STATUS": "success"},
             ("pypi_pending", "github_first_release")),
            ({"PYPI_STATUS": "deferred", "PYPI_DEFERRED_REASON": "", "COMPLETE_STATUS": "success"},
             ("pypi_pending", "project_creation_limit")),
            ({"PYPI_STATUS": "deferred", "PYPI_DEFERRED_REASON": "github_first_release", "COMPLETE_STATUS": "failure"},
             ("failed", "")),
            ({"PYPI_STATUS": "", "PYPI_DEFERRED_REASON": "", "COMPLETE_STATUS": "success"}, ("published", "")),
            ({"PYPI_STATUS": "deferred", "PYPI_DEFERRED_REASON": "github_first_release", "COMPLETE_STATUS": "skipped",
              "RELEASE_STATE": "complete"}, ("published", "already_complete")),
        )
        for environment, expected in cases:
            with self.subTest(environment=environment), tempfile.TemporaryDirectory() as temporary:
                subprocess.run(("bash", "-e", "-o", "pipefail", "-c", script), check=True, env=dict(
                    os.environ, RUNNER_TEMP=temporary, JOB_STATUS="success", RELEASE_REQUIRED="true",
                    TAG_PREFIX="connectors/acme/python/", RELEASE_VERSION="v0.1.0", **environment))
                result = json.loads((Path(temporary) / "release-result" / "release-result.json").read_text())
                self.assertEqual(expected, (result["status"], result["reason"]))

    def test_only_targeted_repair_scopes_pending_pypi_uploads(self) -> None:
        plan_job = self.job("plan")
        step = plan_job.split("      - name: Build pending or targeted repair matrix\n", 1)[1].split("      - ", 1)[0]
        script = textwrap.dedent(step.split("        run: |\n", 1)[1])
        cases = ((("workflow_dispatch", "connectors/target", "false"), []),
                 (("schedule", "", "false"), []), (("workflow_dispatch", "", "true"), []), (("push", "", "false"), []))
        for (event_name, repair_directory, drain), expected_scope in cases:
            with self.subTest(event_name=event_name, drain=drain), tempfile.TemporaryDirectory() as temporary:
                directory = Path(temporary)
                bin_directory = directory / "bin"
                bin_directory.mkdir()
                for command in ("go", "python3"):
                    (bin_directory / command).write_text(f'#!/bin/sh\nprintf "%s\\n" "$@" > "$LOG_DIRECTORY/{command}"\n')
                    (bin_directory / command).chmod(0o755)
                subprocess.run(("bash", "-e", "-o", "pipefail", "-c", script), check=True, env=dict(
                    os.environ, PATH=f"{bin_directory}:{os.environ['PATH']}", LOG_DIRECTORY=temporary,
                    EVENT_NAME=event_name, REPAIR_DIRECTORY=repair_directory, DRAIN_FIRST_PUBLISHES=drain,
                    SOURCE_SHA="a" * 40, RUNNER_TEMP=temporary, GITHUB_OUTPUT=str(directory / "output"),
                    FIRST_PUBLISH_LIMIT="3", PYTHON_GITHUB_FIRST_RELEASE_LIMIT="15", GO_RELEASE_LIMIT="15"))
                select_arguments = (directory / "python3").read_text().splitlines()
                self.assertEqual("select", select_arguments[1])
                self.assertEqual("15", select_arguments[select_arguments.index("--go-release-limit") + 1])
                scope = select_arguments[select_arguments.index("--github-release-limit") + 2:]
                self.assertEqual(["--skip-pending-pypi"], scope)

    def run_guard(self, temporary: Path, *, release_assets: list[str] | None, built_source_sha: str | None,
                  existing_archive: bytes | None = None, pypi_status: str = "deferred") -> subprocess.CompletedProcess:
        """Run the guard step with fake release lookup and gh; a None built source matches the fixture HEAD."""
        publish_job = self.job("publish-language")
        step = publish_job.split("      - name: Check the live release before changing it\n", 1)[1].split(
            "      - name:", 1)[0]
        script = textwrap.dedent(step.split("        run: |\n", 1)[1])
        repository = temporary / "repository"
        repository.mkdir()
        for arguments in (("init", "-q"), ("-c", "user.email=t@example.com", "-c", "user.name=T", "commit", "-q",
                                           "--allow-empty", "-m", "source"), ("remote", "add", "origin", str(repository))):
            subprocess.run(("git", *arguments), cwd=repository, check=True, capture_output=True)
        trusted_source_sha = subprocess.run(("git", "rev-parse", "HEAD"), cwd=repository, check=True,
                                            capture_output=True, text=True).stdout.strip()
        runner_temp = temporary / "runner"
        dist = runner_temp / "language-work" / "dist"
        dist.mkdir(parents=True)
        (dist / "dex_connector_acme-0.1.0-py3-none-any.whl").write_bytes(b"rebuilt wheel")
        (runner_temp / "language-work" / "plan.json").write_text(
            json.dumps({"source_sha": trusted_source_sha if built_source_sha is None else built_source_sha}))
        (runner_temp / "trusted-language-plan.json").write_text(json.dumps({"source_sha": trusted_source_sha}))
        (runner_temp / "language_publish.py").write_text(Path(language_publish.__file__).read_text())
        inventory_source = (Path(language_publish.__file__).parent / "github_release_inventory.py").read_text()
        entry_point = 'if __name__ == "__main__":\n    main()\n'
        self.assertIn(entry_point, inventory_source)
        (runner_temp / "github_release_inventory.py").write_text(inventory_source.replace(
            entry_point, f'if __name__ == "__main__":\n    print({json.dumps(json.dumps(release_assets))})\n'))
        existing = temporary / "existing"
        existing.mkdir()
        if existing_archive is not None:
            (existing / "dex_connector_acme-0.1.0-py3-none-any.whl").write_bytes(existing_archive)
        bin_directory = temporary / "bin"
        bin_directory.mkdir()
        gh = bin_directory / "gh"
        gh.write_text('#!/bin/sh\necho "$@" >> "$GH_LOG"\nwhile [ $# -gt 0 ]; do\n'
                      '  if [ "$1" = --dir ]; then cp "$FAKE_EXISTING"/* "$2"/ 2>/dev/null || true; fi\n'
                      '  shift\ndone\n')
        gh.chmod(0o755)
        return subprocess.run(("bash", "-e", "-o", "pipefail", "-c", script), cwd=repository, capture_output=True,
                              text=True, env=dict(
                                  os.environ, PATH=f"{bin_directory}:{os.environ['PATH']}", RUNNER_TEMP=str(runner_temp),
                                  GITHUB_OUTPUT=str(temporary / "output"), GH_LOG=str(temporary / "gh.log"),
                                  FAKE_EXISTING=str(existing), TAG_PREFIX="connectors/acme/python/",
                                  RELEASE_VERSION="v0.1.0", PYPI_STATUS=pypi_status,
                                  GITHUB_REPOSITORY="superdurable/dex-connectors-library"))

    def test_stale_publish_rerun_never_modifies_a_completed_release(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            result = self.run_guard(directory, built_source_sha="f" * 40, release_assets=[
                "dex_connector_acme-0.1.0-py3-none-any.whl", "language-release.complete"])
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn("release_state=complete\n", (directory / "output").read_text())
            self.assertFalse((directory / "gh.log").exists())
        publish_job = self.job("publish-language")
        for step_name in ("Create or repair language release", "Mark language release complete"):
            step = publish_job.split(f"      - name: {step_name}\n", 1)[1].split("      - name:", 1)[0]
            self.assertIn("steps.guard.outputs.release_state != 'complete'", step.splitlines()[0])

    def test_stale_build_artifact_cannot_repair_an_incomplete_release(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            result = self.run_guard(Path(temporary), built_source_sha="f" * 40,
                                    release_assets=["dex_connector_acme-0.1.0-py3-none-any.whl"])
            self.assertNotEqual(0, result.returncode)
            self.assertIn("stale publish job", result.stderr)

    def test_github_first_repair_keeps_existing_archive_bytes(self) -> None:
        for existing_archive, should_pass in ((b"rebuilt wheel", True), (b"earlier wheel", False)):
            with self.subTest(should_pass=should_pass), tempfile.TemporaryDirectory() as temporary:
                directory = Path(temporary)
                result = self.run_guard(directory, built_source_sha=None, existing_archive=existing_archive,
                                        release_assets=["dex_connector_acme-0.1.0-py3-none-any.whl"])
                self.assertEqual(should_pass, result.returncode == 0, result.stderr)
                self.assertIn("release download", (directory / "gh.log").read_text())
                if should_pass:
                    self.assertIn("release_state=incomplete\n", (directory / "output").read_text())
                else:
                    self.assertIn("different dex_connector_acme-0.1.0-py3-none-any.whl", result.stderr)

    def test_registry_backed_repair_replaces_incomplete_release_archives(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            result = self.run_guard(directory, built_source_sha=None, existing_archive=b"earlier wheel",
                                    pypi_status="published",
                                    release_assets=["dex_connector_acme-0.1.0-py3-none-any.whl"])
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn("release_state=incomplete\n", (directory / "output").read_text())
            self.assertFalse((directory / "gh.log").exists())


COMPLETE_WITHOUT_METADATA = ["dex_connector_acme-0.1.0-py3-none-any.whl", "language-release.complete"]


class SelectConnectorReleaseRepairsTests(unittest.TestCase):
    @staticmethod
    def select(inventory: dict[str, list[str]], limit: int = 20, *, directory: str | None = None,
               created_at: dict[str, str] | None = None, unsupported: dict[str, str] | None = None,
               checked: list[str] | None = None) -> dict[str, list[dict[str, str]]]:
        def unsupported_reason(item: dict[str, str]) -> str | None:
            if checked is not None:
                checked.append(item["tag"])
            return (unsupported or {}).get(item["tag"])
        return language_publish.select_connector_release_repairs(
            inventory, limit, release_created_at=created_at or {}, directory=directory,
            unsupported_reason=unsupported_reason)

    def test_selects_only_complete_connector_language_releases_without_metadata(self) -> None:
        inventory = {
            "connectors/slack/typescript/v0.5.0": COMPLETE_WITHOUT_METADATA,
            "connectors/google/gmail/python/v0.2.1": ["language-release.complete", "connector-release.json"],
            "connectors/acme/python/v0.1.0": ["language-release.complete", "connector-release.json",
                                              "connector-release.json.sha256"],
            "connectors/acme/typescript/v0.2.0": ["acme.tgz"],
            "connectors/acme/typescript/v0.3.0-rc.1": COMPLETE_WITHOUT_METADATA,
            "connectors/acme/go/v0.1.0": ["connector-release.complete"],
            "sdkpython/v0.1.0": COMPLETE_WITHOUT_METADATA,
            "sdkts/v0.1.0": COMPLETE_WITHOUT_METADATA,
            "_inventory_unavailable": [],
        }
        selection = self.select(inventory)
        self.assertEqual(
            [{"directory": "connectors/slack", "language": "typescript", "version": "v0.5.0",
              "tag": "connectors/slack/typescript/v0.5.0"},
             {"directory": "connectors/google/gmail", "language": "python", "version": "v0.2.1",
              "tag": "connectors/google/gmail/python/v0.2.1"}],
            selection["selected"])
        self.assertEqual([], selection["waiting"])

    def test_orders_newest_release_first_and_caps_untargeted_runs(self) -> None:
        inventory = {f"connectors/acme/python/v0.{minor}.0": COMPLETE_WITHOUT_METADATA for minor in range(4)}
        created_at = {"connectors/acme/python/v0.0.0": "2026-01-01T00:00:00Z",
                      "connectors/acme/python/v0.2.0": "2026-03-01T00:00:00Z",
                      "connectors/acme/python/v0.3.0": "2026-02-01T00:00:00Z"}
        checked: list[str] = []
        selection = self.select(inventory, 2, created_at=created_at, checked=checked)
        self.assertEqual(["connectors/acme/python/v0.2.0", "connectors/acme/python/v0.3.0"],
                         [item["tag"] for item in selection["selected"]])
        # An undated tag sorts last; tags past the cap wait unchecked.
        self.assertEqual(["connectors/acme/python/v0.0.0", "connectors/acme/python/v0.1.0"],
                         [item["tag"] for item in selection["waiting"]])
        self.assertEqual(["connectors/acme/python/v0.2.0", "connectors/acme/python/v0.3.0"], checked)

    def test_unsupported_legacy_sources_never_take_a_slot(self) -> None:
        inventory = {"connectors/acme/python/v0.1.0": COMPLETE_WITHOUT_METADATA,
                     "connectors/acme/python/v0.2.0": COMPLETE_WITHOUT_METADATA}
        selection = self.select(inventory, 1, created_at={"connectors/acme/python/v0.2.0": "2026-02-01T00:00:00Z",
                                                          "connectors/acme/python/v0.1.0": "2026-01-01T00:00:00Z"},
                                unsupported={"connectors/acme/python/v0.2.0": "metadata.categories must list 1 or 2"})
        self.assertEqual(["connectors/acme/python/v0.1.0"], [item["tag"] for item in selection["selected"]])
        self.assertEqual([{"directory": "connectors/acme", "language": "python", "version": "v0.2.0",
                           "tag": "connectors/acme/python/v0.2.0", "reason": "metadata.categories must list 1 or 2"}],
                         selection["unsupported"])

    def test_bounds_checks_per_run_and_skips_cached_unsupported_tags(self) -> None:
        tags = [f"connectors/acme/python/v0.{minor}.0" for minor in range(10)]
        inventory = {tag: COMPLETE_WITHOUT_METADATA for tag in tags}
        created_at = {tag: f"2026-01-{minor + 1:02d}T00:00:00Z" for minor, tag in enumerate(tags)}
        unsupported = {tag: "metadata.categories must list 1 or 2" for tag in tags[2:]}
        checked: list[str] = []

        def run(known: dict[str, str]) -> dict[str, list[dict[str, str]]]:
            checked.clear()
            return language_publish.select_connector_release_repairs(
                inventory, 20, release_created_at=created_at, directory=None, check_limit=3, known_unsupported=known,
                unsupported_reason=lambda item: checked.append(item["tag"]) or unsupported.get(item["tag"]))

        # Newest first: v0.9.0..v0.7.0 are checked and rejected, the rest wait unchecked.
        first = run({})
        self.assertEqual(tags[9:6:-1], checked)
        self.assertEqual([], first["selected"])
        self.assertEqual(7, len(first["waiting"]))
        known = {item["tag"]: item["reason"] for item in first["unsupported"]}
        second = run(known)
        self.assertEqual(tags[6:3:-1], checked, "cached tags are not checked again")
        known |= {item["tag"]: item["reason"] for item in second["unsupported"]}
        third = run(known)
        self.assertEqual([tags[3], tags[2], tags[1]], checked)
        self.assertEqual([tags[1]], [item["tag"] for item in third["selected"]])
        self.assertEqual([tags[0]], [item["tag"] for item in third["waiting"]])
        self.assertEqual(8, len(third["unsupported"]))
        with self.assertRaisesRegex(ValueError, "check limit must be positive"):
            language_publish.select_connector_release_repairs(
                inventory, 20, release_created_at={}, directory=None, check_limit=0, unsupported_reason=lambda _: None)

    def test_unsupported_cache_round_trips_and_rejects_invalid_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cache = Path(temporary) / "unsupported.json"
            self.assertEqual({}, language_publish.read_known_unsupported(cache))
            language_publish.write_known_unsupported(cache, {"unsupported": [
                {"tag": "connectors/acme/python/v0.1.0", "reason": "pkce"}]})
            self.assertEqual({"connectors/acme/python/v0.1.0": "pkce"}, language_publish.read_known_unsupported(cache))
            cache.write_text('["connectors/acme/python/v0.1.0"]', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must map release tags"):
                language_publish.read_known_unsupported(cache)

    def test_targeted_repair_takes_the_directorys_whole_backlog(self) -> None:
        inventory = {f"connectors/acme/python/v0.{minor}.0": COMPLETE_WITHOUT_METADATA for minor in range(3)}
        inventory["connectors/acme/chat/python/v0.1.0"] = COMPLETE_WITHOUT_METADATA
        selection = self.select(inventory, 1, directory="connectors/acme")
        self.assertEqual(3, len(selection["selected"]))
        self.assertTrue(all(item["directory"] == "connectors/acme" for item in selection["selected"]))
        with self.assertRaisesRegex(ValueError, "not a connector directory"):
            self.select(inventory, directory="sdkpython")
        with self.assertRaisesRegex(ValueError, "must be positive"):
            self.select(inventory, 0)

    def test_runs_release_artifact_on_the_tagged_manifest(self) -> None:
        item = {"directory": "connectors/acme", "language": "python", "version": "v0.1.0",
                "tag": "connectors/acme/python/v0.1.0"}
        calls: list[tuple[str, ...]] = []

        def run(arguments, **_options):
            calls.append(tuple(arguments))
            if arguments[:2] == ("git", "ls-tree"):
                present = ["catalog.yaml", "connectors/acme/connector.yaml", "connectors/acme/python/pyproject.toml"]
                if has_ui:
                    present.append("connectors/acme/ui/package-lock.json")
                return subprocess.CompletedProcess(arguments, 0, "\n".join(present) + "\n", "")
            if arguments[0] == "git":
                path = arguments[2].split(":", 1)[1]
                self.assertNotIn("package.json", path, "only files the tag has are read")
                contents = manifest_text if path.endswith("connector.yaml") else path
                return subprocess.CompletedProcess(arguments, 0, contents.encode(), b"")
            options = dict(zip(arguments[2::2], arguments[3::2]))
            manifest = Path(options["--manifest"])
            self.assertEqual(manifest_text.encode(), manifest.read_bytes())
            self.assertEqual(b"catalog.yaml", (manifest.parents[2] / "catalog.yaml").read_bytes())
            self.assertFalse((manifest.parent / "typescript").exists())
            self.assertEqual(("python", "v0.1.0", item["tag"]),
                             (options["--language"], options["--version"], options["--tag"]))
            if "--ui-artifact" not in options:
                # connectorctl parses the manifest, so Studio UI is found at any indentation.
                if "studio:" in manifest_text:
                    return subprocess.CompletedProcess(arguments, 4, "", "manifest declares Studio UI but no UI artifact\n")
            else:
                self.assertIn("studio:", manifest_text)
                placeholder = Path(options["--ui-artifact"]).read_bytes()
                self.assertEqual(f"{hashlib.sha256(placeholder).hexdigest()}  connector-ui.tgz\n",
                                 Path(options["--ui-digest"]).read_text())
            return subprocess.CompletedProcess(arguments, returncode, "", stderr.replace("ROOT", str(manifest.parents[2])))

        for manifest_text, has_ui, returncode, stderr, expected, connectorctl_runs in (
                ("spec:\n", False, 0, "", None, 1),
                ("spec:\n  studio:\n", True, 0, "", None, 2),
                ("spec:\n    studio:\n", True, 0, "", None, 2),
                ("spec:\n    studio:\n", False, 0, "", "connectors/acme/python/v0.1.0 declares spec.studio without "
                                                       "connectors/acme/ui/package-lock.json", 1),
                ("spec:\n", False, 3, "validate ROOT/connectors/acme/connector.yaml: invalid connector manifest: pkce\n",
                 "validate connectors/acme/connector.yaml: invalid connector manifest: pkce", 1)):
            with self.subTest(manifest=manifest_text, has_ui=has_ui, returncode=returncode):
                calls.clear()
                self.assertEqual(expected, language_publish.connector_release_unsupported_reason(
                    "/bin/connectorctl", item, run=run))
                self.assertIn(("git", "show", "connectors/acme/python/v0.1.0:connectors/acme/connector.yaml"), calls)
                self.assertEqual(connectorctl_runs, sum(1 for call in calls if call[0] == "/bin/connectorctl"))
        # Any other connectorctl exit is a tool failure, not a verdict on the tag.
        manifest_text, has_ui, returncode, stderr = "spec:\n", False, 1, "write release artifact: disk full\n"
        with self.assertRaisesRegex(language_publish.ReleaseSourceCheckError, "exited 1.*disk full"):
            language_publish.connector_release_unsupported_reason("/bin/connectorctl", item, run=run)

    def test_a_declared_language_without_package_metadata_is_rejected_only_when_the_tag_lacks_it(self) -> None:
        item = {"directory": "connectors/acme", "language": "python", "version": "v0.1.0",
                "tag": "connectors/acme/python/v0.1.0"}
        tag_files = ["catalog.yaml", "connectors/acme/connector.yaml", "connectors/acme/python/pyproject.toml"]

        def run_with(listed: list[str], missing: str = "connectors/acme/typescript/package.json"):
            def run(arguments, **_options):
                if arguments[:2] == ("git", "ls-tree"):
                    return subprocess.CompletedProcess(arguments, 0, "\n".join(listed) + "\n", "")
                if arguments[0] == "git":
                    return subprocess.CompletedProcess(arguments, 0, b"spec:\n", b"")
                root = Path(arguments[3]).parents[2]
                return subprocess.CompletedProcess(arguments, 5, "", f"validate {root}/connectors/acme/connector.yaml: "
                                                   f"spec.languages.x requires {root}/{missing}: missing\n")
            return run

        # The tag itself lacks the file connectorctl names, so the rejection is definite and cacheable.
        self.assertEqual("connectors/acme/python/v0.1.0 declares a language without connectors/acme/typescript/package.json",
                         language_publish.connector_release_unsupported_reason("/bin/connectorctl", item,
                                                                               run=run_with(tag_files)))
        # The tag has the named file, so the snapshot lost it: retry next run.
        for listed, missing in (([*tag_files, "connectors/acme/typescript/package.json"],
                                 "connectors/acme/typescript/package.json"),
                                (tag_files, "connectors/acme/python/pyproject.toml")):
            with self.subTest(missing=missing), self.assertRaisesRegex(language_publish.ReleaseSourceCheckError, "exited 5"):
                language_publish.connector_release_unsupported_reason("/bin/connectorctl", item,
                                                                      run=run_with(listed, missing))

    def test_a_tag_without_catalog_yaml_is_rejected_before_connectorctl_runs(self) -> None:
        item = {"directory": "connectors/acme", "language": "python", "version": "v0.1.0",
                "tag": "connectors/acme/python/v0.1.0"}
        calls: list[tuple[str, ...]] = []

        def run(arguments, **_options):
            calls.append(tuple(arguments))
            return subprocess.CompletedProcess(arguments, 0, "connectors/acme/connector.yaml\n", "")

        self.assertEqual("connectors/acme/python/v0.1.0 has no catalog.yaml",
                         language_publish.connector_release_unsupported_reason("/bin/connectorctl", item, run=run))
        self.assertEqual(1, len(calls))

    def test_git_failures_raise_instead_of_rejecting_the_tag(self) -> None:
        item = {"directory": "connectors/acme", "language": "python", "version": "v0.1.0",
                "tag": "connectors/acme/python/v0.1.0"}
        for failing in ("ls-tree", "show"):
            def run(arguments, **_options):
                if arguments[1] == failing:
                    return subprocess.CompletedProcess(arguments, 128, "", "fatal: unable to read tree")
                if arguments[1] == "ls-tree":
                    return subprocess.CompletedProcess(arguments, 0, "catalog.yaml\nconnectors/acme/connector.yaml\n", "")
                return subprocess.CompletedProcess(arguments, 0, b"spec:\n", b"")
            with self.subTest(failing=failing), self.assertRaises(language_publish.ReleaseSourceCheckError):
                language_publish.connector_release_unsupported_reason("/bin/connectorctl", item, run=run)

    def test_a_failed_check_is_not_cached_and_the_tag_recovers_next_run(self) -> None:
        tag = "connectors/acme/python/v0.1.0"
        inventory = {tag: COMPLETE_WITHOUT_METADATA}
        attempts: list[str] = []

        def unsupported_reason(item: dict[str, str]) -> str | None:
            attempts.append(item["tag"])
            if len(attempts) == 1:
                raise language_publish.ReleaseSourceCheckError("git show failed")
            return None

        with tempfile.TemporaryDirectory() as temporary:
            cache = Path(temporary) / "unsupported.json"
            for expected_selected in ([], [tag]):
                selection = language_publish.select_connector_release_repairs(
                    inventory, 20, release_created_at={}, directory=None, unsupported_reason=unsupported_reason,
                    known_unsupported=language_publish.read_known_unsupported(cache))
                language_publish.write_known_unsupported(cache, selection)
                self.assertEqual(expected_selected, [item["tag"] for item in selection["selected"]])
                self.assertEqual({}, json.loads(cache.read_text()))
            self.assertEqual([tag, tag], attempts)
            self.assertEqual([], selection["check_failed"])


class AttachMissingReleaseAssetsTests(unittest.TestCase):
    def attach(self, directory: Path, published: dict[str, bytes] | None, names: list[str],
               complete: bool = True) -> tuple[list[str], list[str]]:
        assets = []
        for name in names:
            (directory / name).write_bytes(name.encode())
            assets.append(directory / name)
        uploads: list[str] = []
        published_names = None
        if published is not None:
            published_names = frozenset(published) | ({"language-release.complete"} if complete else frozenset())
        uploaded = language_publish.attach_missing_release_assets(
            "connectors/acme/typescript/v0.1.0", assets, published_names,
            download=lambda _tag, name: published[name], upload=lambda _tag, asset: uploads.append(asset.name))
        return uploaded, uploads

    def test_uploads_absent_assets_in_order(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            uploaded, uploads = self.attach(Path(temporary), {}, ["connector-release.json",
                                                                  "connector-release.json.sha256"])
            self.assertEqual(["connector-release.json", "connector-release.json.sha256"], uploads)
            self.assertEqual(uploads, uploaded)

    def test_rerun_skips_identical_assets(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            published = {"connector-ui.tgz": b"connector-ui.tgz", "connector-release.json": b"connector-release.json"}
            uploaded, uploads = self.attach(Path(temporary), published, [
                "connector-ui.tgz", "connector-release.json", "connector-release.json.sha256"])
            self.assertEqual(["connector-release.json.sha256"], uploads)
            self.assertEqual(uploads, uploaded)

    def test_differing_existing_asset_fails_before_any_upload(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ValueError, "already has a different connector-release.json.sha256"):
                self.attach(Path(temporary), {"connector-release.json.sha256": b"other digest"},
                            ["connector-release.json", "connector-release.json.sha256"])

    def test_requires_a_complete_existing_release(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ValueError, "does not exist"):
                self.attach(Path(temporary), None, ["connector-release.json"])
            with self.assertRaisesRegex(ValueError, "has no language-release.complete"):
                self.attach(Path(temporary), {}, ["connector-release.json"], complete=False)


class ConnectorReleaseWorkflowTests(unittest.TestCase):
    workflow = (Path(__file__).resolve().parents[2] / ".github/workflows/release-connector.yml").read_text(
        encoding="utf-8")
    pending_workflow = (Path(__file__).resolve().parents[2] / ".github/workflows/release-pending-pypi.yml").read_text(
        encoding="utf-8")
    candidate_workflow = (Path(__file__).resolve().parents[2] / ".github/workflows/release-candidate.yml").read_text(
        encoding="utf-8")

    @staticmethod
    def job(workflow: str, name: str) -> str:
        """Returns one top-level job, up to the next job header."""
        body = workflow.split(f"\n  {name}:\n", 1)[1]
        following = re.search(r"(?m)^  [a-z][a-z0-9-]*:\s*$", body)
        return body[:following.start()] if following else body

    @staticmethod
    def step_names(job: str) -> list[str]:
        return re.findall(r"(?m)^      - name: (.*)$", job)

    @staticmethod
    def step(job: str, name: str) -> str:
        return job.split(f"      - name: {name}\n", 1)[1].split("\n      - ", 1)[0]

    def test_language_release_uploads_connector_release_before_its_completion_marker(self) -> None:
        for workflow, job_name, metadata_step, create_step, complete_step, first_publish_step in (
                (self.workflow, "publish-language", "Build trusted connector release metadata",
                 "Create or repair language release", "Mark language release complete", "Publish Python package"),
                (self.candidate_workflow, "publish-language", "Build connector release metadata with main's tooling",
                 "Create or repair language pre-release", "Mark language candidate complete",
                 "Publish Python pre-release")):
            with self.subTest(workflow=job_name + create_step):
                job = self.job(workflow, job_name)
                names = self.step_names(job)
                # Metadata is built before any registry upload and attached before the marker.
                self.assertLess(names.index(metadata_step), names.index(first_publish_step))
                self.assertLess(names.index(create_step), names.index(complete_step))
                metadata = self.step(job, metadata_step)
                self.assertIn("release-artifact", metadata)
                self.assertIn('--language "${', metadata)
                self.assertIn('--package "${', metadata)
                create = self.step(job, create_step)
                self.assertEqual(2, create.count('"${RUNNER_TEMP}"/connector-release/*'), "create and repair both attach it")
                self.assertNotIn("connector-release", self.step(job, complete_step))

    def test_publish_job_describes_the_trusted_source_with_mains_connectorctl(self) -> None:
        job = self.job(self.workflow, "publish-language")
        regenerate = self.step(job, "Regenerate trusted release metadata")
        self.assertLess(regenerate.index('go build -o "${RUNNER_TEMP}/connectorctl"'), regenerate.index("git checkout"))
        self.assertIn('"${RUNNER_TEMP}/connectorctl" release-artifact',
                      self.step(job, "Build trusted connector release metadata"))
        self.assertIn("actions/setup-go", job)
        build = self.job(self.workflow, "build-language")
        names = self.step_names(build)
        self.assertLess(names.index("Inspect language release state"), names.index("Restore tagged language source for repair"))
        self.assertIn('go build -o "${RUNNER_TEMP}/connectorctl"', self.step(build, "Inspect language release state"))
        self.assertLess(names.index("Check connector release metadata before publication"),
                        names.index("Plan language release and notes"))
        ui_step = self.step(build, "Build and test Connector Studio UI")
        self.assertIn('--output "${RUNNER_TEMP}/language-work/connector-ui/connector-ui.tgz"', ui_step)
        self.assertNotIn("language-work/dist/", ui_step, "dist/ holds only package archives")

    def test_repair_job_only_adds_assets_to_complete_releases(self) -> None:
        job = self.job(self.workflow, "repair-language-connector-release")
        self.assertIn("needs: [plan]", job)
        self.assertIn("inputs.dry_run != true", job)
        self.assertIn("contents: write", job)
        self.assertNotIn("--clobber", job)
        self.assertNotIn("language-release.complete\" >", job)
        self.assertNotIn("gh release upload", job, "uploads go through attach-missing-release-assets")
        self.assertNotIn("gh release create", job)
        attach = self.step(job, "Attach the missing connector release assets")
        self.assertIn("attach-missing-release-assets", attach)
        self.assertLess(attach.index("connector-release.json\""), attach.index("connector-release.json.sha256"))
        catalog = self.job(self.workflow, "build-catalog")
        self.assertNotIn("repair-language-connector-release", catalog)

    def test_plan_scans_tagged_manifests_only_on_schedule_drain_or_targeted_repair(self) -> None:
        plan = self.job(self.workflow, "plan")
        selection_step = "Select complete language releases that lack connector-release.json"
        step = self.step(plan, selection_step)
        script = textwrap.dedent(step.split("        run: |\n", 1)[1])
        self.assertIn("CONNECTOR_RELEASE_REPAIR_LIMIT: ${{ vars.CONNECTOR_RELEASE_REPAIR_LIMIT || '20' }}", step)
        self.assertIn("CONNECTOR_RELEASE_CHECK_LIMIT: ${{ vars.CONNECTOR_RELEASE_CHECK_LIMIT || '100' }}", step)
        names = self.step_names(plan)
        self.assertEqual(names.index(selection_step) - 1, names.index("Restore the tags that main's tooling cannot describe"))
        self.assertEqual(names.index(selection_step) + 1, names.index("Save the tags that main's tooling cannot describe"))
        self.assertIn("if: steps.connector-release-repairs.outputs.unsupported_cache == 'written'",
                      self.step(plan, "Save the tags that main's tooling cannot describe"))
        empty = 'connector_release_repair_matrix={"include":[]}\nconnector_release_repair_count=0\n'
        selected = 'connector_release_repair_matrix={"include":[{"tag":"t"}]}\nconnector_release_repair_count=1\n'
        cache_arguments = ["--unsupported-cache", "CACHE", "--unsupported-cache-output", "CACHE.next"]
        for event, directory, drain, failing, expected in (
                ("push", "", "false", "", None),
                ("workflow_dispatch", "", "false", "", None),
                ("schedule", "", "false", "", cache_arguments),
                ("workflow_dispatch", "", "true", "", cache_arguments),
                ("workflow_dispatch", "connectors/acme", "false", "", ["--directory", "connectors/acme"]),
                ("schedule", "", "false", "python3", cache_arguments),
                ("schedule", "", "false", "go", None)):
            with self.subTest(event=event, directory=directory, drain=drain, failing=failing), \
                    tempfile.TemporaryDirectory() as temporary:
                directory_path = Path(temporary)
                bin_directory = directory_path / "bin"
                bin_directory.mkdir()
                cache = f"{temporary}/connector-release-unsupported.json"
                for command in ("go", "python3"):
                    # The fake selection writes its outputs and, when asked, the next unsupported cache.
                    body = (f"printf '%s\\n' \"$*\" >> {directory_path}/{command}.log\n"
                            + ("exit 1\n" if command == failing else "")
                            + ("while [ $# -gt 0 ]; do\n"
                               f"  [ \"$1\" = --github-output ] && printf '%s' '{selected}' > \"$2\"\n"
                               "  [ \"$1\" = --unsupported-cache-output ] && printf '{}' > \"$2\"\n"
                               "  shift\ndone\nexit 0\n" if command == "python3" else ""))
                    (bin_directory / command).write_text("#!/bin/sh\n" + body, encoding="utf-8")
                    (bin_directory / command).chmod(0o755)
                output = directory_path / "output"
                subprocess.run(("bash", "-e", "-c", script), check=True, env=dict(
                    os.environ, PATH=f"{bin_directory}:{os.environ['PATH']}", RUNNER_TEMP=temporary,
                    GITHUB_OUTPUT=str(output), EVENT_NAME=event, REPAIR_DIRECTORY=directory,
                    DRAIN_FIRST_PUBLISHES=drain, CONNECTOR_RELEASE_REPAIR_LIMIT="20",
                    CONNECTOR_RELEASE_CHECK_LIMIT="100"), capture_output=True)
                writes_cache = expected == cache_arguments and not failing
                expected_output = empty if expected is None or failing else selected
                if writes_cache:
                    expected_output += "unsupported_cache=written\n"
                self.assertEqual(expected_output, output.read_text())
                self.assertEqual(writes_cache, Path(cache).is_file())
                if expected is None:
                    self.assertFalse((directory_path / "python3.log").exists())
                else:
                    arguments = (directory_path / "python3.log").read_text().replace(cache, "CACHE").split()
                    self.assertEqual("select-connector-release-repairs", arguments[1])
                    self.assertEqual(["--limit", "20", "--check-limit", "100", *expected],
                                     arguments[-4 - len(expected):])


if __name__ == "__main__":
    unittest.main()
