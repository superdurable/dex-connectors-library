# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replay shared connector scenarios only for directly changed connectors."""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import tomllib
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import TextIO

ROOT = Path(__file__).resolve().parents[1]
# Connectors checked at once default to the CPU count; this variable or --workers overrides it.
CONFORMANCE_WORKERS_ENVIRONMENT_VARIABLE = "CONFORMANCE_WORKERS"
# CI shards one connector-conformance job per this many planned connectors, up to the maximum.
CONFORMANCE_CONNECTORS_PER_SHARD = 20
CONFORMANCE_MAX_SHARD_COUNT = 6
NATIVE_WIRE_CONNECTORS = frozenset({
    "connectors/postgresql", "connectors/mysql", "connectors/mongodb", "connectors/microsoft/sql-server",
    "connectors/superdurable/email",
})
# Connector files that no conformance runner builds, reads, or replays.
MUTATION_IRRELEVANT_CONNECTOR_FILES = frozenset({"README.md", "logo.svg"})
MUTATION_IRRELEVANT_CONNECTOR_DIRECTORIES = ("ui/",)
# Selection and operation declarations the self-test depends on beyond the shared runners.
MUTATION_SHARED_SELECTION_FILES = frozenset({
    "cmd/connectorctl/conformance_operations.go", "cmd/connectorctl/conformance_manifest_changes.go",
})
# Root-module package and embed directories of connectorctl; a test checks them against go list -deps.
OPERATION_DISCOVERY_SOURCE_DIRECTORIES = ("cmd/connectorctl", "internal", "schema")
OPERATION_DISCOVERY_MODULE_FILES = frozenset({"go.mod", "go.sum"})
SAFE_MUTATION_UNREACHABLE_BRANCHES = frozenset({"uncertain", "invalidResponse"})
# The metadata file whose presence under <connector>/<language>/ makes a language package that must replay scenarios.
LANGUAGE_PACKAGE_FILES = {"python": "pyproject.toml", "typescript": "package.json",
                          "java": "gradle.properties", "rust": "Cargo.toml"}
# The replay runner each language package must contain, as a glob relative to the package directory.
LANGUAGE_CONFORMANCE_RUNNER_GLOBS = {"python": "tests/test_conformance.py", "typescript": "test/conformance.test.ts",
                                     "java": "src/test/java/**/ConnectorConformanceTest.java",
                                     "rust": "tests/conformance.rs"}
# Builds every sdkjava task that a connector's --include-build replay consumes: compileJava, classes, and jar.
JAVA_SDK_BUILD_COMMAND = ["./gradlew", "--no-daemon", "jar"]
# Rust replays build in a temporary target directory with this prefix, one per connector.
CARGO_TARGET_DIRECTORY_PREFIX = "connector-conformance-cargo-target-"
_CLOCK_FORMAT = re.compile(r"^\d{4}-\d{2}-\d{2}T(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d(?:\.\d{1,3})?Z$")


def language_packages(connector: Path) -> list[tuple[str, Path]]:
    """Return each language and package directory of a connector that has that language's package metadata file."""
    return [(language, connector / language) for language, package_file in LANGUAGE_PACKAGE_FILES.items()
            if (connector / language / package_file).is_file()]


def has_language_conformance_runner(language: str, package: Path) -> bool:
    return any(package.glob(LANGUAGE_CONFORMANCE_RUNNER_GLOBS[language]))


def language_conformance_commands(language: str, package: Path, cargo_target_directory: Path | None = None
                                  ) -> tuple[list[tuple[list[str], Path]], tuple[list[str], Path]]:
    """Return the setup commands and the replay command, each with its working directory, of one language package.

    Every replay command reads the fixture path from CONNECTOR_CONFORMANCE_FIXTURE when it is set, exits nonzero when
    a scenario fails, and names the failing scenario in its output. A Rust replay builds in cargo_target_directory when
    given, instead of the package's own target directory.
    """
    if language == "python":
        return ([(["uv", "sync", "--locked", "--project", str(package)], ROOT)],
                (["uv", "run", "--project", str(package), "pytest", str(package / "tests/test_conformance.py"), "-q"],
                 ROOT))
    if language == "typescript":
        return ([(["npm", "ci", "--prefix", str(package)], ROOT), (["npm", "run", "build", "--prefix", str(package)], ROOT)],
                ([str(package / "node_modules/.bin/vitest"), "run", "test/conformance.test.ts"], package))
    if language == "java":
        return ([], (["./gradlew", "--include-build", str(ROOT / "sdkjava"), "--no-daemon", "--info",
                      "test", "--rerun", "--tests", "*ConnectorConformanceTest"], package))
    if language == "rust":
        command = ["cargo", "test", "--locked", "--test", "conformance"]
        if cargo_target_directory is not None:
            command.extend(["--target-dir", str(cargo_target_directory)])
        lockfile = package / "Cargo.lock"
        if lockfile.is_file():
            with lockfile.open("rb") as stream:
                dependencies = tomllib.load(stream)["package"]
            if any(dependency["name"] == "dex-connectors-sdk" and "source" not in dependency
                   for dependency in dependencies):
                # Unreleased SDK builds have a path dependency in Cargo.lock.
                command.extend(["--config", "patch.crates-io.dex-connectors-sdk.path=" + json.dumps(str(ROOT / "sdkrust"))])
        return ([], (command, package))
    raise ValueError(f"unsupported conformance language: {language}")


def validate_scenario_fixed_clock(scenario: dict[str, object]) -> None:
    """Require a timezone-bearing RFC3339 clock when a scenario fixes time."""
    if "fixedClock" not in scenario:
        return
    clock = scenario["fixedClock"]
    if not isinstance(clock, str) or not _CLOCK_FORMAT.fullmatch(clock):
        raise ValueError(f"{scenario['name']} has an invalid clock timestamp")
    try:
        parsed = datetime.fromisoformat(clock)
    except ValueError as error:
        raise ValueError(f"{scenario['name']} has an invalid clock timestamp") from error
    precision = len(clock.split(".", 1)[1]) - 1 if "." in clock else 0
    formatted = parsed.strftime("%Y-%m-%dT%H:%M:%S")
    if precision:
        formatted += "." + f"{parsed.microsecond:06d}"[:precision]
    if formatted + "Z" != clock:
        raise ValueError(f"{scenario['name']} has an invalid clock timestamp")


def conformance_exemptions() -> dict[str, str]:
    """Load reviewed native-wire exemptions of present connectors; never exempt an HTTP connector."""
    exemption_file = ROOT / "conformance/exemptions.yaml"
    document = json.loads(exemption_file.read_text())
    entries = document.get("exemptions")
    if document.get("schemaVersion") != 1 or not isinstance(entries, list):
        raise ValueError("conformance/exemptions.yaml has an invalid schema")
    exemptions: dict[str, str] = {}
    listed_connectors: set[str] = set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"connector", "reason"}:
            raise ValueError("conformance exemption needs connector and reason")
        connector, reason = entry["connector"], entry["reason"]
        if connector not in NATIVE_WIRE_CONNECTORS:
            raise ValueError(f"{connector} is not an approved native-wire connector")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"{connector} has no exemption reason")
        if connector in listed_connectors:
            raise ValueError(f"{connector} repeats a conformance exemption")
        listed_connectors.add(connector)
        if not (ROOT / connector).exists():
            # A tooling PR reviews an exemption before its connector lands.
            continue
        if not (ROOT / connector / "connector.yaml").is_file():
            raise ValueError(f"{connector} is not a connector")
        exemptions[connector] = reason
    return exemptions


def database_ci_matrix(paths: list[str]) -> list[dict[str, str]]:
    """Select exempt connectors that have a Python or TypeScript package to test."""
    images = {
        "connectors/postgresql": ("postgres:17", "5432"),
        "connectors/mysql": ("mysql:8.4", "3306"),
        "connectors/mongodb": ("mongo:7.0", "27017"),
        "connectors/microsoft/sql-server": ("mcr.microsoft.com/mssql/server:2022-latest", "1433"),
    }
    shared_change = any(path in {"conformance/exemptions.yaml", "script/connector_conformance.py",
                                 ".github/workflows/ci.yml"} for path in paths)
    matrix = []
    for connector in conformance_exemptions():
        if connector not in images:
            continue
        if paths and not shared_change and not any(path.startswith(connector + "/") for path in paths):
            continue
        if not any((ROOT / connector / language / package).is_file() for language, package in (
            ("python", "pyproject.toml"), ("typescript", "package.json")
        )):
            continue
        image, port = images[connector]
        matrix.append({"connector": connector, "image": image, "port": port})
    return matrix


def email_ci_matrix(paths: list[str]) -> list[dict[str, str]]:
    """Select the exempt email connector when it has a language package to test."""
    connector = "connectors/superdurable/email"
    shared_change = any(path in {"conformance/exemptions.yaml", "script/connector_conformance.py",
                                 ".github/workflows/ci.yml"} for path in paths)
    if paths and not shared_change and not any(path.startswith(connector + "/") for path in paths):
        return []
    if connector not in conformance_exemptions():
        return []
    if not any((ROOT / connector / language / package).is_file() for language, package in (
        ("python", "pyproject.toml"), ("typescript", "package.json")
    )):
        return []
    return [{"connector": connector}]


def connector_for_path(path: str) -> Path | None:
    """Find the registered connector owning one source or conformance path."""
    if path.startswith("conformance/connectors/"):
        path = "connectors/" + path.removeprefix("conformance/connectors/")
    if not path.startswith("connectors/"):
        return None
    current = (ROOT / path).parent
    while current != ROOT and ROOT in current.parents:
        if (current / "connector.yaml").is_file():
            return current
        current = current.parent
    return None


def merge_base_revision(base: str, head: str) -> str:
    """Return the merge base that changed paths and manifest comparisons start from."""
    return subprocess.check_output(["git", "merge-base", base, head], cwd=ROOT, text=True).strip()


def changed_paths(base: str, head: str) -> list[str]:
    """Return paths changed since the merge base, including fixture additions."""
    names = subprocess.check_output(
        ["git", "diff", "--name-only", "--no-renames", "-z", merge_base_revision(base, head), head], cwd=ROOT
    )
    return [raw.decode() for raw in names.split(b"\0") if raw]


def changed_connectors(paths: list[str]) -> list[Path]:
    """Select directly changed connectors and fixtures when shared runners change."""
    connectors = {connector for path in paths
                  if (connector := connector_for_path(path)) is not None}
    if has_shared_runner_change(paths):
        connectors.update(ROOT / "connectors" / fixture.relative_to(ROOT / "conformance/connectors").parent
                          for fixture in (ROOT / "conformance/connectors").rglob("scenarios.json"))
    return sorted(connectors)


def has_shared_runner_change(paths: list[str]) -> bool:
    """Report whether a shared conformance runner changed, which affects every fixture."""
    return any(path.startswith("conformance/runners/") or path == "script/connector_conformance.py"
               for path in paths)


def mutation_self_test_connectors(paths: list[str], base_revision: str, head_revision: str) -> list[Path]:
    """Select connectors whose conformance inputs or discovered operations changed.

    Display-only manifest metadata edits select none.
    """
    fixture_connectors = sorted(ROOT / "connectors" / fixture.relative_to(ROOT / "conformance/connectors").parent
                                for fixture in (ROOT / "conformance/connectors").rglob("scenarios.json"))
    if has_shared_runner_change(paths) or any(path in MUTATION_SHARED_SELECTION_FILES for path in paths):
        return fixture_connectors
    connectors: set[Path] = set()
    if any(is_operation_discovery_input(path) for path in paths):
        connectors.update(operation_discovery_changed_connectors(base_revision, head_revision, fixture_connectors))
    manifest_paths: dict[str, Path] = {}
    for path in paths:
        connector = connector_for_path(path)
        if connector is None:
            continue
        connector_relative_path = str(connector.relative_to(ROOT))
        file_in_connector = path.removeprefix(connector_relative_path + "/")
        if file_in_connector == "connector.yaml":
            manifest_paths[path] = connector
        elif not (file_in_connector in MUTATION_IRRELEVANT_CONNECTOR_FILES
                  or file_in_connector.startswith(MUTATION_IRRELEVANT_CONNECTOR_DIRECTORIES)):
            connectors.add(connector)
    pending_manifests = sorted(path for path, connector in manifest_paths.items() if connector not in connectors)
    if pending_manifests:
        changed_manifests = json.loads(subprocess.check_output(
            ["go", "run", "./cmd/connectorctl", "conformance-manifest-changes", base_revision, head_revision,
             *pending_manifests],
            cwd=ROOT, env={**os.environ, "GOWORK": "off"}, text=True,
        ))
        connectors.update(manifest_paths[path] for path in pending_manifests if changed_manifests[path])
    return sorted(connectors)


def is_operation_discovery_input(path: str) -> bool:
    """Report whether a path can change connectorctl conformance-operations output; tests cannot."""
    if path in OPERATION_DISCOVERY_MODULE_FILES:
        return True
    if not path.startswith(tuple(directory + "/" for directory in OPERATION_DISCOVERY_SOURCE_DIRECTORIES)):
        return False
    return not (path.endswith("_test.go") or "/testdata/" in path)


def operation_discovery_archive_paths() -> tuple[str, ...]:
    """Return the root-module paths that build connectorctl at another revision."""
    return (*sorted(OPERATION_DISCOVERY_MODULE_FILES), *OPERATION_DISCOVERY_SOURCE_DIRECTORIES)


def operation_discovery_changed_connectors(
    base_revision: str, head_revision: str, connectors: list[Path]
) -> list[Path]:
    """Select connectors whose conformance-operations output differs; base failures select, head failures raise."""
    with tempfile.TemporaryDirectory() as scratch:
        base_connectorctl = build_connectorctl_at_revision(base_revision, Path(scratch) / "base")
        head_connectorctl = build_connectorctl_at_revision(head_revision, Path(scratch) / "head")

        def has_changed_operations(connector: Path) -> bool:
            manifest = str(connector / "connector.yaml")
            head_output = conformance_operations_output(head_connectorctl, manifest)
            try:
                base_output = conformance_operations_output(base_connectorctl, manifest)
            except subprocess.CalledProcessError as error:
                print(f"{connector.relative_to(ROOT)}: base conformance-operations failed ({error.returncode}); "
                      "selecting it", file=sys.stderr)
                return True
            return json.loads(base_output) != json.loads(head_output)

        with ThreadPoolExecutor(max_workers=min(os.cpu_count() or 4, 8)) as executor:
            changed = list(executor.map(has_changed_operations, connectors))
    selected = [connector for connector, is_changed in zip(connectors, changed) if is_changed]
    for connector in selected:
        print(f"{connector.relative_to(ROOT)}: discovered operations changed", flush=True)
    return selected


def build_connectorctl_at_revision(revision: str, directory: Path) -> Path:
    """Build connectorctl from one revision's root-module sources and return the binary path."""
    directory.mkdir(parents=True)
    archive = subprocess.run(["git", "archive", revision, *operation_discovery_archive_paths()],
                             cwd=ROOT, check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", str(directory)], input=archive, check=True)
    binary = directory / "connectorctl"
    subprocess.run(["go", "build", "-o", str(binary), "./cmd/connectorctl"], cwd=directory,
                   env={**os.environ, "GOWORK": "off"}, check=True)
    return binary


def conformance_operations_output(connectorctl: Path, manifest: str) -> str:
    """Run one connectorctl binary's conformance-operations from the repository root."""
    return subprocess.check_output([str(connectorctl), "conformance-operations", manifest], cwd=ROOT,
                                   env={**os.environ, "GOWORK": "off"}, text=True)


def run_connector(connector: Path, paths: list[str], exemptions: dict[str, str] | None = None,
                  log: TextIO | None = None) -> None:
    """Require each language runner and execute Go, Python, TypeScript, Java, and Rust replay.

    Every Python, TypeScript, Java, and Rust package needs scenarios unless conformance/exemptions.yaml exempts its
    connector. Output goes to log, or standard output when log is None.
    """
    log = sys.stdout if log is None else log
    relative = connector.relative_to(ROOT / "connectors")
    exemption = (exemptions if exemptions is not None else conformance_exemptions()).get(
        str(connector.relative_to(ROOT)))
    if exemption is not None:
        print(f"{connector.relative_to(ROOT)}: exempt ({exemption})", file=log, flush=True)
        return
    fixture = ROOT / "conformance/connectors" / relative / "scenarios.json"
    if not fixture.is_file():
        prefix = str(connector.relative_to(ROOT)) + "/"
        fixture_prefix = "conformance/connectors/" + str(relative) + "/"
        has_language_package = bool(language_packages(connector))
        if has_language_package or any(path.startswith(tuple(prefix + language + "/" for language in LANGUAGE_PACKAGE_FILES))
                                       or path.startswith(fixture_prefix) for path in paths):
            raise ValueError(f"{connector.relative_to(ROOT)} has no conformance scenarios; add "
                             f"{fixture.relative_to(ROOT)} or exempt the connector in conformance/exemptions.yaml")
        return
    document = json.loads(fixture.read_text())
    if document.get("schemaVersion") != 1 or not document.get("scenarios"):
        raise ValueError(f"{fixture.relative_to(ROOT)} has no supported scenarios")
    names = [scenario["name"] for scenario in document["scenarios"]]
    if len(names) != len(set(names)):
        raise ValueError(f"{fixture.relative_to(ROOT)} repeats a scenario name")
    operation_output = subprocess.check_output(
        ["go", "run", "./cmd/connectorctl", "conformance-operations", str(connector / "connector.yaml")],
        cwd=ROOT, env={**os.environ, "GOWORK": "off"}, text=True,
    )
    declared_operations: dict[str, dict[str, object]] = json.loads(operation_output)
    observed_branches: dict[str, set[str]] = {}
    observed_rate_limits: set[str] = set()
    observed_server_errors: set[str] = set()
    observed_transport_failures: set[str] = set()
    observed_uncertainty: set[str] = set()
    for scenario in document["scenarios"]:
        validate_scenario_fixed_clock(scenario)
        if "pending" in scenario:
            raise ValueError(f"{scenario['name']} uses unsupported pending scenario")
        operation = scenario["operation"]
        expected = scenario["expected"]
        if scenario.get("attempts", 1) != len(scenario.get("intermediate", [])) + 1:
            raise ValueError(f"{scenario['name']} has mismatched attempts and intermediate retries")
        provider_requests = sum(exchange.get("transportFailure") != "before-send"
                                for exchange in scenario["exchanges"])
        if expected["requestCount"] != provider_requests:
            raise ValueError(f"{scenario['name']} has a wrong request count")
        if not scenario.get("callId"):
            raise ValueError(f"{scenario['name']} has no Call ID")
        if operation not in declared_operations:
            raise ValueError(f"{fixture.relative_to(ROOT)} names unknown operation {operation}")
        if declared_operations[operation]["kind"] == "mutation":
            if not scenario.get("idempotencyKey"):
                raise ValueError(f"{scenario['name']} needs a recorded production idempotency key")
        elif scenario.get("idempotencyKey"):
            raise ValueError(f"{scenario['name']} is a query with an idempotency key")
        if any("transportFailure" in exchange for exchange in scenario["exchanges"]):
            observed_transport_failures.add(operation)
        branch = expected["branch"]
        final_exchange_index = scenario.get("intermediate", [{}])[-1].get("exchangeCount", 0)
        if not isinstance(final_exchange_index, int) or final_exchange_index < 0 or (
            final_exchange_index > len(scenario["exchanges"])
        ):
            raise ValueError(f"{scenario['name']} has invalid final attempt exchange count")
        classified_status = (scenario["exchanges"][final_exchange_index].get("status", 0)
                             if final_exchange_index < len(scenario["exchanges"]) else 0)
        if expected["retry"]:
            if branch:
                raise ValueError(f"{scenario['name']} has both retry and branch")
            if classified_status == 429:
                observed_rate_limits.add(operation)
            if 500 <= classified_status <= 599:
                observed_server_errors.add(operation)
        elif branch not in declared_operations[operation]["branches"]:
            raise ValueError(f"{scenario['name']} names undeclared branch {branch}")
        elif branch in declared_operations[operation].get("retiredBranches", []):
            raise ValueError(f"{scenario['name']} selects retired branch {branch}; unmark it or fix the connector")
        if not expected["retry"] and "output" not in expected:
            raise ValueError(f"{scenario['name']} has no recorded output")
        if expected["uncertain"]:
            observed_uncertainty.add(operation)
        observed_branches.setdefault(operation, set()).add(branch)
    for operation, declaration in declared_operations.items():
        if operation not in observed_transport_failures:
            raise ValueError(f"{fixture.relative_to(ROOT)} lacks {operation} transport failure coverage")
        if operation not in observed_rate_limits or operation not in observed_server_errors:
            raise ValueError(f"{fixture.relative_to(ROOT)} lacks {operation} separate 429 and 5xx Retry coverage")
        if ("uncertain" in declaration["branches"] and not declaration.get("isSafeToRepeat")
                and "uncertain" not in declaration.get("retiredBranches", [])
                and operation not in observed_uncertainty):
            raise ValueError(f"{fixture.relative_to(ROOT)} lacks {operation} uncertainty coverage")
    for language, language_package in language_packages(connector):
        if not has_language_conformance_runner(language, language_package):
            raise ValueError(f"{language_package.relative_to(ROOT)} has no conformance runner "
                             f"{LANGUAGE_CONFORMANCE_RUNNER_GLOBS[language]}")
        capability_output = subprocess.check_output(
            ["go", "run", "./cmd/connectorctl", "language-capabilities",
             str(connector / "connector.yaml"), language],
            cwd=ROOT, env={**os.environ, "GOWORK": "off"}, text=True,
        )
        for operation in json.loads(capability_output)["operations"]:
            required = set(declared_operations[operation]["branches"])
            if declared_operations[operation].get("isSafeToRepeat"):
                # A safe Mutation retries unknown outcomes, so these branches may stay declared yet unreachable.
                required -= SAFE_MUTATION_UNREACHABLE_BRANCHES
            # A retired branch stays declared for compatibility, but the connector no longer selects it.
            required -= set(declared_operations[operation].get("retiredBranches", []))
            missing = required - observed_branches.get(operation, set())
            if missing:
                raise ValueError(f"{fixture.relative_to(ROOT)} lacks {operation} branches: {sorted(missing)}")
    go_test = connector / "go/zz_generated_conformance_test.go"
    if not go_test.is_file():
        raise ValueError(f"{connector.relative_to(ROOT)} has no Go reference test")
    run_logged_command(["go", "test", "./...", "-run", "^TestConnectorConformance$", "-count=1"],
                       connector / "go", log, env={**os.environ, "GOWORK": "off"})
    # A Rust build is about 1 GiB; deleting it per connector bounds the disk use of a whole-catalog run.
    with tempfile.TemporaryDirectory(prefix=CARGO_TARGET_DIRECTORY_PREFIX) as cargo_target_directory:
        for language, language_package in language_packages(connector):
            setup_commands, (replay_command, replay_directory) = language_conformance_commands(
                language, language_package, Path(cargo_target_directory))
            for command, directory in setup_commands:
                run_logged_command(command, directory, log)
            run_logged_command(replay_command, replay_directory, log)


def conformance_worker_count(requested_workers: int | None, connector_count: int) -> int:
    """Return how many connectors to check at once.

    An explicit request wins, then CONFORMANCE_WORKERS, then the CPU count; never more than the connectors.
    """
    if requested_workers is None:
        configured = os.environ.get(CONFORMANCE_WORKERS_ENVIRONMENT_VARIABLE, "").strip()
        requested_workers = int(configured) if configured else (os.cpu_count() or 1)
    if requested_workers < 1:
        raise ValueError(f"conformance checks need at least one worker, not {requested_workers}")
    return max(1, min(requested_workers, connector_count))


def select_conformance_shard(connectors: list[Path], shard_index: int, shard_count: int) -> list[Path]:
    """Return this shard's connectors: every shard_count-th one of the sorted list, starting at shard_index."""
    if shard_count < 1 or not 0 <= shard_index < shard_count:
        raise ValueError(f"shard index {shard_index} is outside shard count {shard_count}")
    return sorted(connectors)[shard_index::shard_count]


def conformance_ci_matrix(paths: list[str], has_base: bool, planned_connector_count: int) -> list[dict[str, int]]:
    """Return the connector-conformance shards: one for a few connectors, more when most fixtures replay."""
    if (not has_base or has_shared_runner_change(paths)
            or any(path in MUTATION_SHARED_SELECTION_FILES for path in paths)):
        shard_count = CONFORMANCE_MAX_SHARD_COUNT
    else:
        shard_count = min(CONFORMANCE_MAX_SHARD_COUNT,
                          max(1, -(-planned_connector_count // CONFORMANCE_CONNECTORS_PER_SHARD)))
    return [{"shard_index": index, "shard_count": shard_count} for index in range(shard_count)]


def check_connectors_concurrently(connectors: list[Path], check_connector: Callable[[Path, TextIO], None],
                                  requested_workers: int | None, label: str) -> None:
    """Run check_connector for each connector on a bounded thread pool.

    Each connector's log prints whole when it finishes. After a failure, unstarted connectors are cancelled
    and the first failure is raised once running ones finish.
    """
    if not connectors:
        return
    worker_count = conformance_worker_count(requested_workers, len(connectors))
    print(f"{label}: {len(connectors)} connectors, {worker_count} at a time", flush=True)
    if worker_count > 1:
        build_in_repository_java_sdk_once(connectors)
    failures: list[tuple[Path, Exception]] = []
    with ThreadPoolExecutor(max_workers=worker_count) as executor:
        futures = {executor.submit(check_logged_connector, connector, check_connector, label): connector
                   for connector in connectors}
        for future in as_completed(futures):
            if future.cancelled():
                continue
            log_text, failure = future.result()
            sys.stdout.write(log_text)
            sys.stdout.flush()
            if failure is not None:
                failures.append((futures[future], failure))
                for pending in futures:
                    pending.cancel()
    if failures:
        names = ", ".join(str(connector.relative_to(ROOT)) for connector, _ in failures)
        print(f"{label} failed for {names}", file=sys.stderr, flush=True)
        raise failures[0][1]


def build_in_repository_java_sdk_once(connectors: list[Path]) -> None:
    """Build sdkjava before concurrent Java replays so each --include-build finds it up to date.

    Concurrent Gradle builds that compile the shared sdkjava/build directory overwrite each other's classes and jar.
    Cargo needs no equivalent: each Rust package compiles the path-patched sdkrust into its own target directory, and
    Cargo locks a shared target directory.
    """
    if not any(has_language_conformance_runner(language, package)
               for connector in connectors for language, package in language_packages(connector)
               if language == "java"):
        return
    print("Building the in-repository Java SDK once before concurrent replays", flush=True)
    subprocess.run(JAVA_SDK_BUILD_COMMAND, cwd=ROOT / "sdkjava", check=True)


def check_logged_connector(connector: Path, check_connector: Callable[[Path, TextIO], None],
                           label: str) -> tuple[str, Exception | None]:
    """Check one connector, returning its buffered log and the failure it raised, if any."""
    log = io.StringIO()
    name = connector.relative_to(ROOT)
    started = time.monotonic()
    print(f"{label}: {name}", file=log)
    try:
        check_connector(connector, log)
    except Exception as failure:  # check_connectors_concurrently reports it with this connector's log.
        print(f"{label}: {name} FAILED after {time.monotonic() - started:.0f}s: {failure}", file=log)
        if isinstance(failure, subprocess.CalledProcessError) and failure.output:
            print(failure.output, file=log)
        return log.getvalue(), failure
    print(f"{label}: {name} passed in {time.monotonic() - started:.0f}s", file=log)
    return log.getvalue(), None


def run_logged_command(command: list[str], cwd: Path, log: TextIO, env: dict[str, str] | None = None) -> None:
    """Run a command with its combined output in log; raise CalledProcessError on failure."""
    result = subprocess.run(command, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            check=False)
    if result.returncode != 0:
        raise subprocess.CalledProcessError(result.returncode, command, result.stdout)
    log.write(result.stdout)


def mutation_self_test(connectors: list[Path], requested_workers: int | None = None) -> None:
    """Prove recordings and all port runners reject representative weak expectations.

    Connectors run concurrently: each writes mutated fixtures to its own temporary directory and builds only its
    own packages; check_connectors_concurrently first builds the shared Java SDK their Java replays include.
    """
    if not connectors:
        return
    with tempfile.TemporaryDirectory(prefix="connector-conformance-connectorctl-") as directory:
        connectorctl = Path(directory) / "connectorctl"
        subprocess.run(["go", "build", "-o", str(connectorctl), "./cmd/connectorctl"], cwd=ROOT,
                       env={**os.environ, "GOWORK": "off"}, check=True)
        check_connectors_concurrently(
            connectors, lambda connector, log: mutation_self_test_connector(connector, connectorctl, log),
            requested_workers, "Mutation self-test")


def mutation_self_test_connector(connector: Path, connectorctl: Path, log: TextIO) -> None:
    """Prove one connector's recordings and port runners reject weak expectations, logging to log.

    Every Rust replay of the connector shares one temporary Cargo target directory, deleted when the connector ends.
    """
    with tempfile.TemporaryDirectory(prefix=CARGO_TARGET_DIRECTORY_PREFIX) as cargo_target_directory:
        mutate_connector_fixtures(connector, connectorctl, Path(cargo_target_directory), log)


def mutate_connector_fixtures(connector: Path, connectorctl: Path, cargo_target_directory: Path, log: TextIO) -> None:
    """Replay each representative fixture mutation through every runner and require each runner to reject it."""
    relative = connector.relative_to(ROOT / "connectors")
    fixture_path = ROOT / "conformance/connectors" / relative / "scenarios.json"
    if not fixture_path.is_file():
        return
    original = json.loads(fixture_path.read_text())
    operation_output = subprocess.check_output(
        [str(connectorctl), "conformance-operations", str(connector / "connector.yaml")],
        cwd=ROOT, env={**os.environ, "GOWORK": "off"}, text=True,
    )
    declared_operations = json.loads(operation_output)
    commands = {"go": (["go", "test", ".", "-run", "^TestConnectorConformance$", "-count=1"],
                       connector / "go")}
    for language, language_package in language_packages(connector):
        setup_commands, replay = language_conformance_commands(language, language_package, cargo_target_directory)
        for command, directory in setup_commands:
            run_logged_command(command, directory, log)
        commands[language] = replay
    implemented_operations = {
        language: set(json.loads(subprocess.check_output(
            [str(connectorctl), "language-capabilities", str(connector / "connector.yaml"), language],
            cwd=ROOT, env={**os.environ, "GOWORK": "off"}, text=True,
        ))["operations"])
        for language in commands if language != "go"
    }
    candidates = scenarios_every_port_replays_first(original["scenarios"], implemented_operations)
    scenario = next((item for item in candidates
                     if item["exchanges"] and not item["expected"]["retry"]), None)
    if scenario is None:
        raise ValueError(f"{relative} has no completed provider scenario to mutate")
    mutation_sources = [("classification", scenario), ("exchange", scenario),
                        ("wrong-output-field", scenario), ("pending-passing-go", scenario)]
    list_output_scenario = next((item for item in candidates
                                 if isinstance(item["expected"].get("output"), dict)
                                 and any(isinstance(value, list)
                                         for value in item["expected"]["output"].values())), None)
    query_scenario = next((item for item in candidates
                           if any(exchange.get("query") for exchange in item["exchanges"])), None)
    optional_query_scenario = next((item for item in candidates
                                    if any(field in item["input"] and field in exchange.get("query", {})
                                           for field in declared_operations[item["operation"]]["optionalInputFields"]
                                           for exchange in item["exchanges"])), None)
    form_scenario = next((item for item in candidates
                          if any(exchange.get("form") for exchange in item["exchanges"])), None)
    header_scenario = next((item for item in candidates
                            if any(exchange.get("requestHeaders") for exchange in item["exchanges"])), None)
    read_server_error = next((item for item in candidates if item["expected"]["retry"]
                              and declared_operations[item["operation"]]["kind"] == "query"
                              and any(500 <= exchange.get("status", 0) <= 599
                                      for exchange in item["exchanges"])), None)
    mime_scenario = next((item for item in candidates
                          if any("$rawMime" in exchange.get("requestBody", {})
                                  for exchange in item["exchanges"])), None)
    multipart_scenario = next((item for item in candidates
                               if any(isinstance(exchange.get("requestBody"), dict)
                                      and len(exchange["requestBody"].get("$multipart", [])) >= 2
                                      for exchange in item["exchanges"])), None)
    multipart_named_scenario = next((item for item in candidates
                                     if any(isinstance(exchange.get("requestBody"), dict)
                                            and len(exchange["requestBody"].get("$multipart", [])) >= 2
                                            and any("Content-Disposition" in part["headers"]
                                                    for part in exchange["requestBody"].get("$multipart", []))
                                            for exchange in item["exchanges"])), None)
    multipart_related_scenario = next((item for item in candidates
                                       if any(isinstance(exchange.get("requestBody"), dict)
                                              and len(exchange["requestBody"].get("$multipart", [])) >= 2
                                              and "multipart/related" in str(exchange.get("requestHeaders", {}).get("Content-Type", ""))
                                              for exchange in item["exchanges"])), None)
    keyed_scenario = next((item for item in candidates
                           if item.get("idempotencyKey")), None)
    synthetic_random_scenario = next((item for item in candidates
                                      if item.get("randomRequestFields") and any(
                                          exchange.get("requestBody") for exchange in item["exchanges"])), None)
    heartbeat_scenario = next((item for item in candidates
                               if any("heartbeat" in intermediate
                                      for intermediate in item.get("intermediate", []))), None)
    final_heartbeat_scenario = next((item for item in candidates
                                     if "heartbeat" in item["expected"]), None)
    cleared_heartbeat_scenario = next((item for item in candidates
                                       if item["expected"].get("heartbeat") == {"cleared": True}
                                       or any(value.get("heartbeat") == {"cleared": True}
                                              for value in item.get("intermediate", []))), None)
    no_heartbeat_scenario = next((item for item in candidates
                                  if declared_operations[item["operation"]]["kind"] == "mutation"
                                  and "priorHeartbeat" in item and "heartbeat" not in item["expected"]), None)
    mutation_sources.extend((name, source) for name, source in (
        ("dropped-query", query_scenario), ("renamed-query", query_scenario),
        ("renamed-optional-query", optional_query_scenario),
        ("changed-form-value", form_scenario), ("read-5xx-classification", read_server_error),
        ("changed-header-value", header_scenario),
        ("mime-subject", mime_scenario), ("mime-recipient", mime_scenario),
        ("mime-body", mime_scenario), ("random-idempotency-key", keyed_scenario),
        ("multipart-part-name", multipart_named_scenario), ("multipart-part-body", multipart_scenario),
        ("multipart-missing-part", multipart_scenario), ("multipart-part-order", multipart_scenario),
        ("multipart-part-content-type", multipart_related_scenario),
        ("wrong-nonempty-list", list_output_scenario),
        ("synthetic-random-digest", synthetic_random_scenario),
        ("wrong-heartbeat-shape", heartbeat_scenario),
        ("port-heartbeat-shape", heartbeat_scenario),
        ("present-null-for-clear", cleared_heartbeat_scenario),
        ("wrong-final-heartbeat-shape", final_heartbeat_scenario),
        ("extra-heartbeat", no_heartbeat_scenario),
    ) if source is not None)
    for mutation, source in mutation_sources:
        changed = json.loads(json.dumps(source))
        marker = {
            "classification": "__wrong_conformance_branch__",
            "exchange": "/wrong-conformance-path",
            "renamed-query": "__wrong_conformance_query__",
            "changed-form-value": "__wrong_conformance_form__",
            "read-5xx-classification": "__wrong_read_5xx_branch__",
            "changed-header-value": "__wrong_conformance_header__",
            "wrong-output-field": "__wrong_output_field__",
            "mime-subject": "__wrong_mime_subject__",
            "mime-recipient": "__wrong_mime_recipient__",
            "mime-body": "__wrong_mime_body__",
        }.get(mutation, "unasserted query")
        if mutation in ("classification", "read-5xx-classification"):
            changed["expected"]["branch"] = marker
            if mutation == "read-5xx-classification":
                changed["expected"]["retry"] = False
        elif mutation == "exchange":
            changed["exchanges"][0]["path"] = marker
        elif mutation in ("dropped-query", "renamed-query"):
            exchange = next(exchange for exchange in changed["exchanges"] if exchange.get("query"))
            key, value = next(iter(exchange["query"].items()))
            del exchange["query"][key]
            if mutation == "renamed-query":
                exchange["query"][marker] = value
        elif mutation == "renamed-optional-query":
            optional_fields = declared_operations[changed["operation"]]["optionalInputFields"]
            exchange = next(exchange for exchange in changed["exchanges"]
                            if any(field in changed["input"] and field in exchange.get("query", {})
                                   for field in optional_fields))
            field = next(field for field in optional_fields if field in changed["input"]
                         and field in exchange["query"])
            renamed = re.sub(r"(?<!^)(?=[A-Z])", "_", field).lower()
            exchange["query"][renamed if renamed != field else field + "_renamed"] = exchange["query"].pop(field)
        elif mutation == "changed-header-value":
            exchange = next(exchange for exchange in changed["exchanges"] if exchange.get("requestHeaders"))
            name = next(iter(exchange["requestHeaders"]))
            exchange["requestHeaders"][name] = marker
        elif mutation == "wrong-output-field":
            changed["expected"]["output"][marker] = "wrong"
        elif mutation == "wrong-nonempty-list":
            key = next(key for key, value in changed["expected"]["output"].items()
                       if isinstance(value, list))
            changed["expected"]["output"][key] = ["__wrong_nonempty_list__"]
        elif mutation == "wrong-heartbeat-shape":
            intermediate = next(value for value in changed["intermediate"] if "heartbeat" in value)
            intermediate["heartbeat"] = {"__wrong_heartbeat_shape__": True}
        elif mutation == "wrong-final-heartbeat-shape":
            changed["expected"]["heartbeat"] = {"__wrong_heartbeat_shape__": True}
        elif mutation in ("port-heartbeat-shape", "present-null-for-clear", "extra-heartbeat"):
            pass
        elif mutation.startswith("mime-"):
            exchange = next(exchange for exchange in changed["exchanges"]
                            if "$rawMime" in exchange.get("requestBody", {}))
            mime = exchange["requestBody"]["$rawMime"]
            if mutation == "mime-subject":
                exchange["requestBody"]["$rawMime"] = re.sub(r"Subject: [^\r\n]+", "Subject: " + marker, mime, count=1)
            elif mutation == "mime-recipient":
                exchange["requestBody"]["$rawMime"] = re.sub(r"To: [^\r\n]+", "To: " + marker, mime, count=1)
            else:
                exchange["requestBody"]["$rawMime"] = mime.replace("Update", marker, 1)
        elif mutation.startswith("multipart-"):
            exchange = next(exchange for exchange in changed["exchanges"]
                            if isinstance(exchange.get("requestBody"), dict)
                            and len(exchange["requestBody"].get("$multipart", [])) >= 2
                            and (mutation != "multipart-part-name" or
                                 any("Content-Disposition" in part["headers"]
                                     for part in exchange["requestBody"]["$multipart"]))
                            and (mutation != "multipart-part-content-type" or
                                 "multipart/related" in str(exchange.get("requestHeaders", {}).get("Content-Type", ""))))
            parts = exchange["requestBody"]["$multipart"]
            if mutation == "multipart-part-name":
                part = next(part for part in parts if "Content-Disposition" in part["headers"])
                part["headers"]["Content-Disposition"][0] += "; name=wrong"
            elif mutation == "multipart-part-content-type":
                parts[0]["headers"]["Content-Type"][0] += "; mismatch=1"
            elif mutation == "multipart-part-body":
                parts[0]["bodyBase64"] = "d3Jvbmc="
            elif mutation == "multipart-missing-part":
                parts.pop()
            else:
                parts[0], parts[1] = parts[1], parts[0]
        elif mutation == "random-idempotency-key":
            changed["idempotencyKey"] = "random-00000000-0000-4000-8000-000000000000"
        elif mutation == "synthetic-random-digest":
            pointer = changed["randomRequestFields"][0].split("/")[1:]
            exchange = next(exchange for exchange in changed["exchanges"] if exchange.get("requestBody"))
            field = exchange["requestBody"]
            for component in pointer:
                field = field[component]
            field["$syntheticSha256"] = "0" * 64
        elif mutation == "pending-passing-go":
            changed["pending"] = True
        else:
            exchange = next(exchange for exchange in changed["exchanges"] if exchange.get("form"))
            key = next(iter(exchange["form"]))
            exchange["form"][key] = marker
        document = {**original, "scenarios": [changed if item["name"] == source["name"] else item
                                             for item in original["scenarios"]]}
        with tempfile.TemporaryDirectory(prefix="connector-conformance-") as directory:
            fixture = Path(directory) / "scenarios.json"
            fixture.write_text(json.dumps(document))
            selected_commands = ({language: value for language, value in commands.items() if language != "go"}
                                 if mutation in ("port-heartbeat-shape", "present-null-for-clear", "extra-heartbeat") else commands)
            for language, (command, cwd) in selected_commands.items():
                if not does_language_replay(language, changed["operation"], implemented_operations):
                    print(f"Mutation {mutation}: {relative} {language} runner skipped; its package does not "
                          f"implement {changed['operation']}", file=log)
                    continue
                result = subprocess.run(command, cwd=cwd, text=True, capture_output=True, check=False,
                                        env={**os.environ, "GOWORK": "off",
                                             "CONNECTOR_CONFORMANCE_FIXTURE": str(fixture),
                                             **({"CONNECTOR_CONFORMANCE_MUTATE_HEARTBEAT": changed["name"]}
                                                if mutation == "port-heartbeat-shape" else {}),
                                             **({"CONNECTOR_CONFORMANCE_MUTATE_CLEAR_AS_NULL": changed["name"]}
                                                if mutation == "present-null-for-clear" else {}),
                                             **({"CONNECTOR_CONFORMANCE_MUTATE_EXTRA_HEARTBEAT": changed["name"]}
                                                if mutation == "extra-heartbeat" else {})})
                if result.returncode == 0:
                    raise AssertionError(f"{relative} {language} runner accepted {mutation} mutation")
                if mutation != "pending-passing-go" and changed["name"] not in result.stdout + result.stderr:
                    raise AssertionError(f"{relative} {language} runner did not exercise {changed['name']}")
                print(f"Mutation {mutation}: {relative} {language} runner rejected fixture", file=log)


def scenarios_every_port_replays_first(scenarios: list[dict], implemented_operations: dict[str, set[str]]) -> list[dict]:
    """Order scenarios so mutations prefer ones that every language package replays, keeping fixture order."""
    return sorted(scenarios, key=lambda item: not all(
        item["operation"] in operations for operations in implemented_operations.values()))


def does_language_replay(language: str, operation: str, implemented_operations: dict[str, set[str]]) -> bool:
    """Report whether a runner replays an operation; Go replays all, and ports only what their package implements."""
    return language == "go" or operation in implemented_operations[language]


def main() -> None:
    """Run changed connectors, or explicitly named local connector directories."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=os.environ.get("CONNECTOR_BASE"))
    parser.add_argument("--head", default=os.environ.get("CONNECTOR_HEAD", "HEAD"))
    parser.add_argument("--connector", action="append", default=[])
    parser.add_argument("--include-connector", action="append", default=[],
                        help="also replay this connector, such as one the CI plan selected; works with or without --base")
    parser.add_argument("--mutation-self-test", action="store_true")
    parser.add_argument("--workers", type=int,
                        help="connectors to check at once; defaults to $CONFORMANCE_WORKERS, then the CPU count")
    parser.add_argument("--shard-index", type=int, default=int(os.environ.get("CONFORMANCE_SHARD_INDEX") or 0),
                        help="check only this shard of the selected connectors; defaults to $CONFORMANCE_SHARD_INDEX")
    parser.add_argument("--shard-count", type=int, default=int(os.environ.get("CONFORMANCE_SHARD_COUNT") or 1),
                        help="number of shards; defaults to $CONFORMANCE_SHARD_COUNT, then 1")
    parser.add_argument("--conformance-ci-matrix", action="store_true")
    parser.add_argument("--planned-connector-count", type=int, default=0)
    parser.add_argument("--database-ci-matrix", action="store_true")
    parser.add_argument("--email-ci-matrix", action="store_true")
    arguments = parser.parse_args()
    exemptions = conformance_exemptions()
    if arguments.database_ci_matrix:
        paths = changed_paths(arguments.base, arguments.head) if arguments.base else []
        print(json.dumps({"include": database_ci_matrix(paths)}))
        return
    if arguments.email_ci_matrix:
        paths = changed_paths(arguments.base, arguments.head) if arguments.base else []
        print(json.dumps({"include": email_ci_matrix(paths)}))
        return
    if arguments.conformance_ci_matrix:
        paths = changed_paths(arguments.base, arguments.head) if arguments.base else []
        print(json.dumps({"include": conformance_ci_matrix(paths, bool(arguments.base),
                                                           arguments.planned_connector_count)}))
        return
    if arguments.mutation_self_test:
        if arguments.connector:
            connectors = sorted({(ROOT / path).resolve() for path in arguments.connector})
        elif arguments.base:
            connectors = mutation_self_test_connectors(
                changed_paths(arguments.base, arguments.head),
                merge_base_revision(arguments.base, arguments.head), arguments.head)
        else:
            connectors = sorted(
                ROOT / "connectors" / fixture.relative_to(ROOT / "conformance/connectors").parent
                for fixture in (ROOT / "conformance/connectors").rglob("scenarios.json")
            )
        connectors = select_conformance_shard([connector for connector in connectors
                                               if str(connector.relative_to(ROOT)) not in exemptions],
                                              arguments.shard_index, arguments.shard_count)
        mutation_self_test(connectors, arguments.workers)
        return
    if arguments.connector:
        connectors = sorted({(ROOT / path).resolve() for path in arguments.connector})
        paths = []
    elif arguments.base or arguments.include_connector:
        paths = changed_paths(arguments.base, arguments.head) if arguments.base else []
        connectors = sorted({*changed_connectors(paths), *(ROOT / path for path in arguments.include_connector)})
    else:
        parser.error("supply --base, --connector, or --include-connector")
    for connector in connectors:
        if not (connector / "connector.yaml").is_file():
            parser.error(f"{connector} is not a connector directory")
    check_connectors_concurrently(
        select_conformance_shard(connectors, arguments.shard_index, arguments.shard_count),
        lambda connector, log: run_connector(connector, paths, exemptions, log), arguments.workers, "Conformance")


if __name__ == "__main__":
    main()
