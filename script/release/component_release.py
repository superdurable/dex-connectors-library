# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

from __future__ import annotations

import argparse
import base64
import email.parser
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import tarfile
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path

if __package__:
    from .github_release_inventory import (GitHubRateLimitError, TRANSIENT_CONNECTION_ERRORS, github_json,
                                           is_certificate_verification_failure, release_assets)
else:
    sys.path.insert(0, str(Path(__file__).parent))
    from github_release_inventory import (GitHubRateLimitError, TRANSIENT_CONNECTION_ERRORS, github_json,
                                          is_certificate_verification_failure, release_assets)

PYPI_LOOKUP_ATTEMPTS = 4
GO_DIRECT_DOWNLOAD_ATTEMPTS = 5
GO_DIRECT_DOWNLOAD_INITIAL_DELAY_SECONDS = 5.0
# Git's text for GitHub throttling or an outage; Go wraps it as "invalid version".
TRANSIENT_GIT_HTTP_ERRORS = tuple(f"the requested url returned error: {status}"
                                  for status in (403, 429, 500, 502, 503, 504))
NPM_LOOKUP_ATTEMPTS = 4
# npm error codes for a dropped or refused connection, DNS failure, timeout, rate limit, or registry outage.
TRANSIENT_NPM_ERROR_CODES = ("ECONNRESET", "ECONNREFUSED", "ETIMEDOUT", "ESOCKETTIMEDOUT", "EAI_AGAIN", "EPIPE",
                             "E429", "E500", "E502", "E503", "E504", "socket hang up")

VERSION_PATTERN = re.compile(r"^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
RELEASE_ARTIFACT_VERSION_PATTERN = re.compile(r"^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-rc\.[1-9][0-9]*)?$")
LIBRARY_MODULE_PATH = "github.com/superdurable/dex-connectors-library"
CONNECTOR_MODULE_PATH_PREFIX = f"{LIBRARY_MODULE_PATH}/connectors/"
CONNECTOR_RELEASE_COMPLETE_ASSET = "connector-release.complete"
NPM_REPOSITORY_URL = "git+https://github.com/superdurable/dex-connectors-library.git"
LANGUAGE_DISPLAY_NAMES = {"go": "Go", "python": "Python", "typescript": "TypeScript", "java": "Java", "rust": "Rust"}
# Languages that release a registry package beside the Go module, each from <connector directory>/<language>.
PACKAGE_LANGUAGES = ("python", "typescript", "java", "rust")
# The package URL type of each language; dex-connector.json names it as package.ecosystem.
LANGUAGE_PACKAGE_ECOSYSTEMS = {"python": "pypi", "typescript": "npm", "java": "maven", "rust": "cargo"}
# The file that names and versions a language package; module_path and declared_package_version read it.
LANGUAGE_PACKAGE_METADATA_FILES = {"python": "pyproject.toml", "typescript": "package.json",
                                   "java": "gradle.properties", "rust": "Cargo.toml"}
LANGUAGE_SDK_TAG_PREFIXES = {"python": "sdkpython/", "typescript": "sdkts/", "java": "sdkjava/", "rust": "sdkrust/"}
JAVA_GROUP_ID = "io.superdurable"
JAVA_SDK_ARTIFACT_ID = "dex-connectors-sdk"
RUST_SDK_CRATE = "dex-connectors-sdk"
# Packages of these languages may be checked before their SDK version's first release; see is_sdk_release_pending.
PENDING_SDK_RELEASE_LANGUAGES = ("java", "rust")
# Release builds pass -PreleaseVersion; the snapshot default names the version the sdkjava source releases next.
JAVA_SDK_SNAPSHOT_VERSION_PATTERN = re.compile(
    r"providers\.gradleProperty\('releaseVersion'\)\.getOrElse\('([0-9]+\.[0-9]+\.[0-9]+)-SNAPSHOT'\)")
# validate-language-package --print-sdk-build-mode prints one of these for the CI build of a Java or Rust package.
SDK_BUILD_MODE_REGISTRY = "registry"
SDK_BUILD_MODE_IN_REPOSITORY = "in-repository-sdk"
GIT_SHOW_REF_EXISTS_MINIMUM_VERSION = "2.43"
# Git exits with this code for an unknown option, such as --exists before 2.43.
GIT_USAGE_ERROR_EXIT_CODE = 129
# Cargo.lock names crates.io by its git index or its sparse index.
CRATES_IO_LOCK_SOURCES = frozenset({"registry+https://github.com/rust-lang/crates.io-index",
                                    "sparse+https://index.crates.io/"})
REGISTRY_LOOKUP_ATTEMPTS = 4
REGISTRY_USER_AGENT = "dex-connector-release/1"
JAVA_PROPERTY_LINE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9_.-]*)\s*=\s*(\S+)\s*$")
RELEASE_LANGUAGE_ALTERNATIVES = "go|python|typescript|java|rust"
# The only accepted markers: "(breaking)" and "(breaking: python, typescript)".
CANONICAL_BREAKING_MARKER_PATTERN = re.compile(
    rf"\(breaking(?:: (?:{RELEASE_LANGUAGE_ALTERNATIVES})(?:, (?:{RELEASE_LANGUAGE_ALTERNATIVES}))*)?\)"
)
# Any spelling a contributor may mean as a marker; non-canonical ones fail closed.
BREAKING_MARKER_CANDIDATE_PATTERN = re.compile(r"\(\s*breaking\s*(?::[^)]*)?\)", re.IGNORECASE)
UNCLOSED_BREAKING_MARKER_PATTERN = re.compile(r"\(\s*breaking\s*:", re.IGNORECASE)
MARKDOWN_FENCE_OPENING_PATTERN = re.compile(r"^ {0,3}(`{3,}|~{3,})")
MARKDOWN_INLINE_CODE_SPAN_PATTERN = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", re.DOTALL)
CANONICAL_BREAKING_MARKER_SYNTAX = ("(breaking) or (breaking: <language>[, <language>...]) with lowercase "
                                    "go, python, typescript, java, or rust separated by a comma and one space")


@dataclass(frozen=True)
class ReleasePlan:
    component_path: str
    module_path: str
    baseline_tag: str
    baseline_version: str
    bump: str
    version: str
    tag: str
    source_sha: str
    commits: tuple[str, ...]


@dataclass(frozen=True)
class ConnectorDependency:
    module_path: str
    version: str
    tag: str


class DependencyReleaseLookup:
    """Reads tags, GitHub releases, and module downloads; tests override it to stay offline."""

    def __init__(self, main_ref: str) -> None:
        self.main_ref = main_ref

    def has_tag(self, tag: str) -> bool:
        return has_git_tag(tag)

    def is_tag_reachable_from_main(self, tag: str) -> bool:
        if git("rev-parse", "--verify", "--quiet", f"{self.main_ref}^{{commit}}", check=False).returncode != 0:
            raise ValueError(f"main branch ref is missing: {self.main_ref}; fetch it or pass --main-ref")
        result = git("merge-base", "--is-ancestor", tag, self.main_ref, check=False)
        if result.returncode in (0, 1):
            return result.returncode == 0
        raise GitTagLookupError(f"cannot check whether {self.main_ref} reaches {tag}: "
                                f"{result.stderr.strip() or f'exit status {result.returncode}'}")

    def release_asset_names(self, tag: str, allow_missing: bool = False) -> frozenset[str]:
        try:
            cache_path = (os.environ.get("GH_SDK_RELEASE_CACHE_PATH")
                          if tag.startswith(tuple(LANGUAGE_SDK_TAG_PREFIXES.values())) else None)
            assets = release_assets(tag, os.environ.get("GH_RELEASE_INVENTORY_PATH"), cache_path=cache_path)
        except GitHubRateLimitError as error:
            raise RuntimeError(f"infrastructure failure: GitHub release lookup for {tag}: {error}") from error
        except RuntimeError as error:
            raise ValueError(f"cannot read the GitHub release for {tag}: {error}") from error
        if assets is None:
            if allow_missing:
                return frozenset()
            raise ValueError(f"cannot read the GitHub release for {tag}: release not found (HTTP 404)")
        return assets

    def is_language_sdk_published(self, language: str, version: str) -> bool:
        if language == "python":
            for attempt in range(1, PYPI_LOOKUP_ATTEMPTS + 1):
                try:
                    with urllib.request.urlopen(f"https://pypi.org/pypi/dex-connectors-sdk/{version}/json", timeout=15) as response:
                        return response.status == 200
                except urllib.error.HTTPError as error:
                    if error.code == 404:
                        return False
                    if attempt == PYPI_LOOKUP_ATTEMPTS or not (error.code == 429 or 500 <= error.code <= 599):
                        raise ValueError(f"PyPI SDK lookup failed: HTTP {error.code}") from error
                except TRANSIENT_CONNECTION_ERRORS as error:
                    if attempt == PYPI_LOOKUP_ATTEMPTS or is_certificate_verification_failure(error):
                        raise ValueError(f"PyPI SDK lookup failed: {getattr(error, 'reason', error)}") from error
                time.sleep(2 ** attempt)
            raise AssertionError("retry loop always returns or raises")
        if language == "java":
            return self.is_registry_url_published(
                f"https://repo1.maven.org/maven2/{JAVA_GROUP_ID.replace('.', '/')}/{JAVA_SDK_ARTIFACT_ID}/{version}/"
                f"{JAVA_SDK_ARTIFACT_ID}-{version}.pom", "Maven Central SDK lookup")
        if language == "rust":
            return self.is_registry_url_published(
                f"https://crates.io/api/v1/crates/{RUST_SDK_CRATE}/{version}", "crates.io SDK lookup")
        if language != "typescript":
            raise ValueError(f"unsupported language: {language}")
        for attempt in range(1, NPM_LOOKUP_ATTEMPTS + 1):
            result = subprocess.run(("npm", "view", f"@superdurable/connectors-sdk@{version}", "version", "--json",
                                     "--registry", "https://registry.npmjs.org"),
                                    capture_output=True, text=True, check=False)
            if result.returncode == 0:
                return json.loads(result.stdout) == version
            if "E404" in result.stderr:
                return False
            if attempt == NPM_LOOKUP_ATTEMPTS or not any(code in result.stderr for code in TRANSIENT_NPM_ERROR_CODES):
                raise ValueError(f"npm SDK lookup failed: {result.stderr.strip()[:500]}")
            time.sleep(2 ** attempt)
        raise AssertionError("retry loop always returns or raises")

    def is_registry_url_published(self, url: str, description: str) -> bool:
        """Returns whether url answers 200, False on 404, retrying 429, 5xx, and connection failures."""
        request = urllib.request.Request(url, headers={"User-Agent": REGISTRY_USER_AGENT})
        for attempt in range(1, REGISTRY_LOOKUP_ATTEMPTS + 1):
            try:
                with urllib.request.urlopen(request, timeout=15) as response:
                    return response.status == 200
            except urllib.error.HTTPError as error:
                if error.code == 404:
                    return False
                if attempt == REGISTRY_LOOKUP_ATTEMPTS or not (error.code == 429 or 500 <= error.code <= 599):
                    raise ValueError(f"{description} failed: HTTP {error.code}") from error
            except TRANSIENT_CONNECTION_ERRORS as error:
                if attempt == REGISTRY_LOOKUP_ATTEMPTS or is_certificate_verification_failure(error):
                    raise ValueError(f"{description} failed: {getattr(error, 'reason', error)}") from error
            time.sleep(2 ** attempt)
        raise AssertionError("retry loop always returns or raises")

    def download_module_directly(self, component_path: Path, module: str, version: str) -> None:
        """Runs go mod download in the connector module; Go adds any missing go.sum entry."""
        environment = dict(os.environ)
        environment["GOWORK"] = "off"
        environment["GOPROXY"] = "direct"
        environment["GONOSUMDB"] = LIBRARY_MODULE_PATH
        environment.update(github_git_authentication_environment(environment))
        for attempt in range(1, GO_DIRECT_DOWNLOAD_ATTEMPTS + 1):
            result = subprocess.run(
                ("go", "mod", "download", f"{module}@{version}"),
                cwd=component_path,
                env=environment,
                check=False,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            if result.returncode == 0:
                return
            is_transient = any(marker in result.stderr.lower() for marker in TRANSIENT_GIT_HTTP_ERRORS)
            if attempt == GO_DIRECT_DOWNLOAD_ATTEMPTS or not is_transient:
                raise ValueError(
                    f"{module}@{version} is not downloadable with GOWORK=off GOPROXY=direct: {result.stderr.strip()}"
                )
            time.sleep(GO_DIRECT_DOWNLOAD_INITIAL_DELAY_SECONDS * 2 ** (attempt - 1))


def github_git_authentication_environment(environment: dict[str, str]) -> dict[str, str]:
    """Returns Git configuration variables that authenticate Git's GitHub reads with GH_TOKEN or GITHUB_TOKEN.

    Hosted runners share IP addresses, so anonymous reads hit GitHub's limit and fail with HTTP 403.
    The header travels in the environment, never in a command line, and Git does not print it.
    Returns no variables when neither token is set.
    """
    token = environment.get("GH_TOKEN") or environment.get("GITHUB_TOKEN")
    if not token:
        return {}
    index = int(environment.get("GIT_CONFIG_COUNT") or "0")
    credentials = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    return {
        "GIT_CONFIG_COUNT": str(index + 1),
        f"GIT_CONFIG_KEY_{index}": "http.https://github.com/.extraheader",
        f"GIT_CONFIG_VALUE_{index}": f"AUTHORIZATION: basic {credentials}",
    }


def git(*arguments: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ("git", *arguments),
        check=check,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


class GitTagLookupError(ValueError):
    """A git ref query failed, so whether the tag exists is unknown; it never means the tag is missing."""


def has_git_tag(tag: str) -> bool:
    """Return whether the local repository has the tag.

    Requires git 2.43 or later for show-ref --exists. A failed query, including an older git, raises
    GitTagLookupError instead of returning False.
    """
    result = git("show-ref", "--exists", f"refs/tags/{tag}", check=False)
    if result.returncode == 0:
        return True
    if result.returncode == 2:
        return False
    if result.returncode == GIT_USAGE_ERROR_EXIT_CODE:
        raise GitTagLookupError(f"cannot read git tag {tag}: git show-ref --exists requires git "
                                f"{GIT_SHOW_REF_EXISTS_MINIMUM_VERSION} or later; upgrade git")
    raise GitTagLookupError(f"cannot read git tag {tag}: {result.stderr.strip() or f'exit status {result.returncode}'}")


def parse_version(version: str) -> tuple[int, int, int]:
    match = VERSION_PATTERN.fullmatch(version)
    if match is None:
        raise ValueError(f"invalid stable semantic version: {version}")
    return tuple(int(part) for part in match.groups())


def connector_release_title(display_name: str, language: str, version: str) -> str:
    """Returns the GitHub release title, such as `Stripe Python v0.1.0`, for one connector language."""
    if language not in LANGUAGE_DISPLAY_NAMES:
        raise ValueError(f"unsupported connector release language: {language}")
    if RELEASE_ARTIFACT_VERSION_PATTERN.fullmatch(version) is None:
        raise ValueError(f"invalid connector release version: {version}")
    trimmed_display_name = display_name.strip()
    if not trimmed_display_name or any(not character.isprintable() for character in trimmed_display_name):
        raise ValueError(f"invalid connector display name: {display_name!r}")
    return f"{trimmed_display_name} {LANGUAGE_DISPLAY_NAMES[language]} {version}"


def next_version(baseline: str, bump: str) -> str:
    if bump not in {"major", "minor", "patch"}:
        raise ValueError(f"invalid version bump: {bump}")
    if not baseline:
        if bump != "minor":
            raise ValueError("the first component release must use the minor bump")
        return "v0.1.0"
    major, minor, patch = parse_version(baseline)
    if bump == "major":
        return f"v{major + 1}.0.0"
    if bump == "minor":
        return f"v{major}.{minor + 1}.0"
    return f"v{major}.{minor}.{patch + 1}"


def version_bump(baseline: str, target: str) -> str:
    """Classifies a declared version against the component's latest release; a declared version may skip versions."""
    target_parts = parse_version(target)
    if not baseline:
        return "minor"
    baseline_parts = parse_version(baseline)
    if target_parts <= baseline_parts:
        raise ValueError(f"{target} must be after {baseline}")
    if target_parts[0] > baseline_parts[0]:
        return "major"
    if target_parts[1] > baseline_parts[1]:
        return "minor"
    return "patch"


def validate_release_ref(ref: str) -> None:
    if ref != "refs/heads/main":
        raise ValueError("component releases can run only from main")


def module_path(component_path: Path) -> str:
    if (component_path / "pyproject.toml").is_file():
        project = tomllib.loads((component_path / "pyproject.toml").read_text(encoding="utf-8")).get("project", {})
        if not isinstance(project.get("name"), str):
            raise ValueError(f"{component_path}/pyproject.toml has no project name")
        return project["name"]
    if (component_path / "package.json").is_file():
        return json.loads((component_path / "package.json").read_text(encoding="utf-8"))["name"]
    if (component_path / "gradle.properties").is_file():
        properties = java_package_properties(component_path)
        if not properties.get("group") or not properties.get("artifactId"):
            raise ValueError(f"{component_path}/gradle.properties has no group and artifactId")
        return f"{properties['group']}:{properties['artifactId']}"
    if (component_path / "Cargo.toml").is_file():
        package = tomllib.loads((component_path / "Cargo.toml").read_text(encoding="utf-8")).get("package", {})
        if not isinstance(package.get("name"), str):
            raise ValueError(f"{component_path}/Cargo.toml has no package name")
        return package["name"]
    go_mod = component_path / "go.mod"
    for line in go_mod.read_text(encoding="utf-8").splitlines():
        if line.startswith("module "):
            return line.removeprefix("module ").strip()
    raise ValueError(f"{go_mod} does not declare a module")


def java_package_properties(component_path: Path) -> dict[str, str]:
    """Read the key=value lines of a Java package's gradle.properties; comments and other separators are skipped."""
    return parse_java_package_properties((component_path / "gradle.properties").read_text(encoding="utf-8"))


def parse_java_package_properties(text: str) -> dict[str, str]:
    """Parse the key=value lines of gradle.properties text; comments and other separators are skipped."""
    properties: dict[str, str] = {}
    for line in text.splitlines():
        if match := JAVA_PROPERTY_LINE.fullmatch(line):
            properties[match.group(1)] = match.group(2)
    return properties


def declared_package_version(component_path: Path) -> str:
    if (component_path / "package.json").is_file():
        return json.loads((component_path / "package.json").read_text(encoding="utf-8"))["version"]
    if (component_path / "gradle.properties").is_file():
        version = java_package_properties(component_path).get("version")
        if not version:
            raise ValueError(f"{component_path}/gradle.properties has no version")
        return version
    if (component_path / "Cargo.toml").is_file():
        version = tomllib.loads((component_path / "Cargo.toml").read_text(encoding="utf-8")).get("package", {}).get("version")
        if not isinstance(version, str):
            raise ValueError(f"{component_path}/Cargo.toml has no literal package version")
        return version
    project_section = (component_path / "pyproject.toml").read_text(encoding="utf-8").split("[project]", 1)
    if len(project_section) != 2:
        raise ValueError(f"{component_path}/pyproject.toml has no [project] section")
    match = re.search(r'''^version\s*=\s*["']([^"']+)["']\s*(?:#.*)?$''', project_section[1].split("\n[", 1)[0], re.MULTILINE)
    if match is None:
        raise ValueError(f"{component_path}/pyproject.toml has no project version")
    return match.group(1)


def validate_npm_publish_manifest(package_json: Path, manifest: dict[str, object]) -> None:
    if not isinstance(manifest, dict):
        raise ValueError(f"{package_json} must contain a JSON object")
    if manifest.get("private") is True:
        raise ValueError(f"{package_json} is private and cannot be published; remove private before release")
    package_directory = package_json.parent
    if package_directory.name == "sdkts":
        expected_directory = "sdkts"
    elif "connectors" in package_directory.parts:
        connector_index = package_directory.parts.index("connectors")
        expected_directory = "/".join(package_directory.parts[connector_index:])
    else:
        raise ValueError(f"{package_json} is outside a TypeScript SDK or connector directory")
    repository = manifest.get("repository")
    if (not isinstance(repository, dict) or repository.get("type") != "git"
            or repository.get("url") != NPM_REPOSITORY_URL
            or repository.get("directory") != expected_directory):
        raise ValueError(f"{package_json} repository must declare type git, url {NPM_REPOSITORY_URL}, "
                         f"and directory {expected_directory} for npm provenance")


def reachable_tags(tag_prefix: str) -> list[tuple[tuple[int, int, int], str, str]]:
    prefixes = [tag_prefix]
    if tag_prefix.startswith("connectors/") and tag_prefix.endswith("/go/"):
        prefixes.append(tag_prefix.removesuffix("go/"))
    candidates: list[tuple[tuple[int, int, int], str, str]] = []
    for prefix in prefixes:
        result = git(
            "for-each-ref",
            "--merged=HEAD",
            "--format=%(refname:short)",
            f"refs/tags/{prefix}*",
        )
        for tag in result.stdout.splitlines():
            version = tag.removeprefix(prefix)
            try:
                key = parse_version(version)
            except ValueError:
                continue
            candidates.append((key, tag, version))
    return sorted(candidates)


def latest_reachable_tag(tag_prefix: str) -> tuple[str, str]:
    candidates = reachable_tags(tag_prefix)
    if not candidates:
        return "", ""
    _, tag, version = candidates[-1]
    return tag, version


def language_component_suffixes() -> tuple[str, ...]:
    """Returns the /<language> suffix of every connector language package component."""
    return tuple("/" + language for language in PACKAGE_LANGUAGES)


def component_commits(component_path: str, baseline_tag: str, release_ref: str = "HEAD") -> tuple[str, ...]:
    revision = f"{baseline_tag}..{release_ref}" if baseline_tag else release_ref
    paths = [component_path]
    if component_path.startswith("connectors/") and component_path.endswith("/go"):
        paths.append(str(Path(component_path).parent))
    if component_path.startswith("connectors/") and component_path.endswith(language_component_suffixes()):
        paths.append(str(Path(component_path).parent / "connector.yaml"))
    result = git(
        "log",
        "--first-parent",
        "--format=%H",
        revision,
        "--",
        *paths,
    )
    return tuple(line for line in result.stdout.splitlines() if line)


def create_plan(
    component_path: str,
    tag_prefix: str,
    bump: str = "",
    target_version: str = "",
) -> ReleasePlan:
    path = Path(component_path)
    if not path.is_dir() or not any((path / name).is_file()
                                    for name in ("go.mod", *LANGUAGE_PACKAGE_METADATA_FILES.values())):
        raise ValueError(f"component has no supported package manifest: {component_path}")
    package_json = path / "package.json"
    if package_json.is_file():
        validate_npm_publish_manifest(package_json, json.loads(package_json.read_text(encoding="utf-8")))
    if bool(bump) == bool(target_version):
        raise ValueError("exactly one of bump or target version is required")
    candidates = reachable_tags(tag_prefix)
    latest_tag = candidates[-1][1] if candidates else ""
    latest_version = candidates[-1][2] if candidates else ""
    if target_version:
        version = target_version
        target_key = parse_version(version)
        target_is_reachable = any(candidate[0] == target_key for candidate in candidates)
        if latest_version and target_key < parse_version(latest_version) and not target_is_reachable:
            raise ValueError(f"target version {version} is behind latest release {latest_version}")
        if target_is_reachable:
            previous = [candidate for candidate in candidates if candidate[0] < target_key]
            baseline_tag = previous[-1][1] if previous else ""
            baseline_version = previous[-1][2] if previous else ""
            release_ref = tag_prefix + version
        else:
            baseline_tag = latest_tag
            baseline_version = latest_version
            release_ref = "HEAD"
        bump = version_bump(baseline_version, version)
    else:
        baseline_tag = latest_tag
        baseline_version = latest_version
        version = next_version(baseline_version, bump)
        release_ref = "HEAD"
        target_is_reachable = False
    commits = component_commits(component_path, baseline_tag, release_ref)
    if not commits:
        raise ValueError(f"{component_path} has no changes since {baseline_tag or 'repository creation'}")
    tag = tag_prefix + version
    tag_exists = git("show-ref", "--verify", "--quiet", f"refs/tags/{tag}", check=False).returncode == 0
    if tag_exists and not target_is_reachable:
        raise ValueError(f"release tag already exists: {tag}")
    source_sha = git("rev-parse", f"{tag}^{{commit}}" if target_is_reachable else "HEAD").stdout.strip()
    module = module_path(path)
    if not (path / "go.mod").is_file() and declared_package_version(path) != version.removeprefix("v"):
        raise ValueError(f"{path} package version must equal planned release {version}")
    major = parse_version(version)[0]
    if (path / "go.mod").is_file() and major >= 2 and not module.endswith(f"/v{major}"):
        raise ValueError(f"module path must end in /v{major} before releasing {version}")
    return ReleasePlan(
        component_path=component_path,
        module_path=module,
        baseline_tag=baseline_tag,
        baseline_version=baseline_version,
        bump=bump,
        version=version,
        tag=tag,
        source_sha=source_sha,
        commits=commits,
    )


def commit_message(commit: str) -> str:
    return git("show", "-s", "--format=%B", commit).stdout.strip()


def commit_changes_beyond_language_descriptor(commit: str, component_path: str) -> bool:
    if not component_path.startswith("connectors/") or not component_path.endswith(language_component_suffixes()):
        return True
    parents = git("rev-list", "--parents", "-n", "1", commit).stdout.split()
    if len(parents) > 1:
        changed_paths = git("diff", "--name-only", parents[1], commit, "--", component_path).stdout.splitlines()
    else:
        changed_paths = git(
            "diff-tree", "--root", "-r", "--no-commit-id", "--name-only", commit, "--", component_path,
        ).stdout.splitlines()
    if not changed_paths:
        return True
    for changed_path in changed_paths:
        parts = Path(changed_path).relative_to(component_path).parts
        is_python_descriptor = (component_path.endswith("/python") and len(parts) == 4
                                and parts[:2] == ("src", "dex_connectors")
                                and parts[3] == "dex-connector.json")
        is_package_root_descriptor = (component_path.endswith(("/typescript", "/rust"))
                                      and parts == ("dex-connector.json",))
        is_java_descriptor = (component_path.endswith("/java") and len(parts) >= 6
                              and parts[:5] == ("src", "main", "resources", "META-INF", "dex-connectors")
                              and parts[-1] == "dex-connector.json")
        if not (is_python_descriptor or is_package_root_descriptor or is_java_descriptor):
            return True
    return False


def associated_pull_request(repository: str, commit: str) -> dict[str, object] | None:
    pulls, _ = github_json(f"https://api.github.com/repos/{repository}/commits/{commit}/pulls")
    if not isinstance(pulls, list):
        raise ValueError(f"GitHub pull request lookup returned invalid data for {commit}")
    return pulls[0] if pulls else None


def component_language(component_path: str) -> str:
    """Returns the package language a component releases: go, python, typescript, java, or rust."""
    if component_path == "sdkpython" or component_path.endswith("/python"):
        return "python"
    if component_path == "sdkts" or component_path.endswith("/typescript"):
        return "typescript"
    if component_path == "sdkjava" or component_path.endswith("/java"):
        return "java"
    if component_path == "sdkrust" or component_path.endswith("/rust"):
        return "rust"
    return "go"


def text_outside_markdown_code(text: str) -> str:
    """Returns text with Markdown fenced code blocks and inline code spans replaced by spaces."""
    kept_lines: list[str] = []
    fence = ""
    for line in text.splitlines(keepends=True):
        if fence:
            stripped = line.strip()
            if (len(line) - len(line.lstrip(" ")) <= 3 and stripped.startswith(fence)
                    and stripped == fence[0] * len(stripped)):
                fence = ""
            kept_lines.append("\n")
            continue
        opening = MARKDOWN_FENCE_OPENING_PATTERN.match(line)
        if opening is not None and not (opening.group(1)[0] == "`" and "`" in line[opening.end():]):
            fence = opening.group(1)
            kept_lines.append("\n")
            continue
        kept_lines.append(line)
    return MARKDOWN_INLINE_CODE_SPAN_PATTERN.sub(" ", "".join(kept_lines))


def marked_breaking_languages(*texts: str) -> frozenset[str]:
    """Returns the languages the breaking markers in texts name.

    "(breaking)" names every language; "(breaking: go, typescript)" names only
    those listed. Markdown code is documentation and never a marker. Any other
    spelling, such as "(Breaking)", "(breaking : go)", "(breaking: ts)", or an
    unclosed "(breaking:", raises ValueError, so a typo never hides a breaking
    change.
    """
    languages: set[str] = set()
    for text in texts:
        prose = text_outside_markdown_code(text)
        for match in BREAKING_MARKER_CANDIDATE_PATTERN.finditer(prose):
            marker = match.group(0)
            if CANONICAL_BREAKING_MARKER_PATTERN.fullmatch(marker) is None:
                raise ValueError(f"invalid breaking marker {marker!r}: write {CANONICAL_BREAKING_MARKER_SYNTAX}")
            if marker == "(breaking)":
                languages.update(LANGUAGE_DISPLAY_NAMES)
            else:
                languages.update(marker.removeprefix("(breaking: ").removesuffix(")").split(", "))
        unclosed = UNCLOSED_BREAKING_MARKER_PATTERN.search(BREAKING_MARKER_CANDIDATE_PATTERN.sub(" ", prose))
        if unclosed is not None:
            raise ValueError(f"invalid breaking marker {unclosed.group(0)!r} is missing its closing ')': "
                             f"write {CANONICAL_BREAKING_MARKER_SYNTAX}")
    return frozenset(languages)


def release_notes(plan: ReleasePlan, repository: str) -> tuple[str, bool]:
    breaking: list[str] = []
    changes: list[str] = []
    entries: dict[str, tuple[str, bool]] = {}
    for commit in plan.commits:
        message = commit_message(commit)
        pull = associated_pull_request(repository, commit) if repository else None
        if pull is None:
            title = message.splitlines()[0]
            body = message
            url = f"https://github.com/{repository}/commit/{commit}" if repository else commit
            author = ""
        else:
            title = str(pull.get("title", ""))
            body = str(pull.get("body") or "")
            url = str(pull.get("html_url", ""))
            user = pull.get("user") or {}
            author = f" by @{user.get('login')}" if isinstance(user, dict) and user.get("login") else ""
        breaking_languages = marked_breaking_languages(title, body, message)
        is_breaking = (component_language(plan.component_path) in breaking_languages
                       and commit_changes_beyond_language_descriptor(commit, plan.component_path))
        clean_title = CANONICAL_BREAKING_MARKER_PATTERN.sub("", title).strip()
        entry = f"- [{clean_title}]({url}){author}"
        key = url if pull is not None and url else commit
        previous = entries.get(key)
        entries[key] = (entry, is_breaking or (previous[1] if previous else False))
    for entry, is_breaking in entries.values():
        (breaking if is_breaking else changes).append(entry)
    if (plan.component_path.startswith("connectors/") and plan.component_path.endswith("/go")
            and plan.baseline_tag == str(Path(plan.component_path).parent) + "/" + plan.baseline_version):
        previous_module = f"{LIBRARY_MODULE_PATH}/{Path(plan.component_path).parent.as_posix()}"
        breaking.insert(0, f"- Moved from `{previous_module}` to `{plan.module_path}`.")
    sections = ["## Breaking Changes", "", *(breaking or ["None."]), "", "## Changes", "", *(changes or ["None."]), ""]
    return "\n".join(sections), bool(breaking)


def validate_breaking_bump(plan: ReleasePlan, has_breaking_changes: bool) -> None:
    if not has_breaking_changes:
        return
    baseline_major = parse_version(plan.baseline_version)[0] if plan.baseline_version else 0
    if baseline_major == 0 and plan.bump == "patch":
        raise ValueError("a v0 breaking release cannot use a patch bump")
    is_go_module_migration = (
        plan.component_path.startswith("connectors/")
        and plan.component_path.endswith("/go")
        and plan.baseline_tag == str(Path(plan.component_path).parent) + "/" + plan.baseline_version
        and plan.bump == "minor"
        and plan.version == next_version(plan.baseline_version, "minor")
    )
    if baseline_major >= 1 and plan.bump != "major" and not is_go_module_migration:
        raise ValueError("a v1+ breaking release requires a major bump")


def write_github_output(path: Path, plan: ReleasePlan) -> None:
    values = {"version": plan.version, "tag": plan.tag, "baseline_tag": plan.baseline_tag,
              "module_path": plan.module_path, "source_sha": plan.source_sha}
    if any(ord(character) < 32 or ord(character) == 127 for value in values.values() for character in value):
        raise ValueError("GitHub output values cannot contain control characters")
    path.write_text("".join(f"{name}={value}\n" for name, value in values.items()), encoding="utf-8")


def write_language_release_manifest(
    output: Path, language: str, package: str, version: str, tag: str, source_sha: str, assets: list[Path]
) -> None:
    if language not in PACKAGE_LANGUAGES:
        raise ValueError("language release requires Python, TypeScript, Java, or Rust")
    if not RELEASE_ARTIFACT_VERSION_PATTERN.fullmatch(version) or not tag.endswith("/" + version):
        raise ValueError("language release tag and version disagree")
    verify_language_artifacts(language, package, version, assets)
    artifact_digests: dict[str, str] = {}
    for asset in assets:
        digest = hashlib.sha256(asset.read_bytes()).hexdigest()
        artifact_digests[asset.name] = digest
        asset.with_name(asset.name + ".sha256").write_text(f"{digest}  {asset.name}\n", encoding="utf-8")
    output.write_text(
        json.dumps({"language": language, "package": package, "version": version,
                    "tag": tag, "sourceSha": source_sha, "artifacts": artifact_digests}, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    output.with_name(output.name + ".sha256").write_text(
        f"{hashlib.sha256(output.read_bytes()).hexdigest()}  {output.name}\n", encoding="utf-8"
    )


def verify_language_artifacts(language: str, package: str, version: str, assets: list[Path]) -> None:
    """Reject package builds whose archive identity or file set differs from the release plan."""
    if language in {"java", "rust"}:
        verify_java_or_rust_artifacts(language, package, version, assets)
        return
    if language not in {"python", "typescript"}:
        raise ValueError(f"unsupported language: {language}")
    if len(assets) != (2 if language == "python" else 1) or len({asset.name for asset in assets}) != len(assets):
        raise ValueError("language release has an unexpected artifact count")
    expected_version = version.removeprefix("v")
    if language == "python":
        expected_version = expected_version.replace("-rc.", "rc")
    suffixes = sorted(
        ".whl" if asset.name.endswith(".whl") else
        ".tar.gz" if asset.name.endswith(".tar.gz") else
        ".tgz" if asset.name.endswith(".tgz") else "invalid"
        for asset in assets
    )
    if suffixes != ([".tar.gz", ".whl"] if language == "python" else [".tgz"]):
        raise ValueError("language release has unexpected artifact types")
    if len({asset.parent.resolve() for asset in assets}) != 1:
        raise ValueError("language release artifacts must share a directory")
    expected_names = {asset.name for asset in assets}
    entries = [path for path in assets[0].parent.iterdir() if path.is_file() or path.is_symlink()]
    if any(path.is_symlink() for path in entries):
        raise ValueError("language release directory contains non-regular files")
    actual_names = {path.name for path in entries}
    release_names = expected_names | {name + ".sha256" for name in expected_names} | {"language-release.json", "language-release.json.sha256"}
    if actual_names != expected_names and actual_names != release_names:
        raise ValueError("language release directory contains unexpected files")
    for asset in assets:
        connector_manifest_bytes: bytes | None = None
        connector_manifest_path = ""
        if language == "typescript":
            actual_name, actual_version = npm_tarball_identity(asset)
            if package != "@superdurable/connectors-sdk" and (actual_name, actual_version) == (package, expected_version):
                with tarfile.open(asset, "r:gz") as archive:
                    connector_manifest_path, connector_manifest_bytes = read_archive_connector_manifest(
                        archive, ["package/dex-connector.json"]
                    )
        elif asset.name.endswith(".whl"):
            expected_distribution = python_distribution_filename(package)
            if not asset.name.startswith(f"{expected_distribution}-{expected_version}-"):
                raise ValueError("wheel filename differs from planned package and version")
            with zipfile.ZipFile(asset) as archive:
                entries = archive.infolist()
                names = [entry.filename for entry in entries]
                if len(set(names)) != len(names) or any(not safe_archive_path(name) for name in names):
                    raise ValueError("wheel has duplicate or unsafe paths")
                if any(stat.S_IFMT(entry.external_attr >> 16) == stat.S_IFLNK for entry in entries):
                    raise ValueError("wheel contains a symbolic link")
                dist_info = {"/".join(parts[:index + 1]) for name in names
                             for parts in [name.split("/")] for index, part in enumerate(parts)
                             if part.endswith(".dist-info")}
                expected_info = f"{expected_distribution}-{expected_version}.dist-info"
                if dist_info != {expected_info}:
                    raise ValueError("wheel dist-info directory differs from planned package and version")
                metadata_path = f"{expected_info}/METADATA"
                if names.count(metadata_path) != 1:
                    raise ValueError("wheel must contain one METADATA file")
                metadata = email.parser.Parser().parsestr(archive.read(metadata_path).decode("utf-8"))
                actual_name, actual_version = metadata.get("Name"), metadata.get("Version")
                if package != "dex-connectors-sdk" and (actual_name, actual_version) == (package, expected_version):
                    connector_manifest_path, connector_manifest_bytes = read_wheel_connector_manifest(archive, names)
        else:
            expected_distribution = python_distribution_filename(package)
            expected_root = f"{expected_distribution}-{expected_version}"
            if asset.name != f"{expected_root}.tar.gz":
                raise ValueError("sdist filename differs from planned package and version")
            with tarfile.open(asset, "r:gz") as archive:
                members = archive.getmembers()
                names = [member.name for member in members]
                if (len(set(names)) != len(names) or
                    any(not safe_archive_path(name) or name.split("/")[0] != expected_root or
                        not (member.isfile() or member.isdir()) for name, member in zip(names, members))):
                    raise ValueError("sdist has duplicate, unsafe, or unexpected paths")
                info = [member for member in members if member.name.endswith("/PKG-INFO")]
                if len(info) != 1 or info[0].name != f"{expected_root}/PKG-INFO" or not info[0].isfile():
                    raise ValueError("sdist must contain one PKG-INFO file")
                member = archive.extractfile(info[0])
                if member is None:
                    raise ValueError("sdist PKG-INFO is unreadable")
                metadata = email.parser.Parser().parsestr(member.read().decode("utf-8"))
                actual_name, actual_version = metadata.get("Name"), metadata.get("Version")
                if package != "dex-connectors-sdk" and (actual_name, actual_version) == (package, expected_version):
                    connector_manifest_path, connector_manifest_bytes = read_archive_connector_manifest(
                        archive, [name for name in names if re.fullmatch(
                            re.escape(expected_root) + r"/src/dex_connectors/[^/]+/dex-connector\.json", name
                        )]
                    )
        if actual_name != package or actual_version != expected_version:
            raise ValueError(f"{asset.name} identity {actual_name}@{actual_version} differs from planned {package}@{expected_version}")
        if connector_manifest_bytes is not None:
            import_package = verify_packaged_connector_manifest(connector_manifest_bytes, language, package, expected_version)
            if language == "python":
                import_root = "" if asset.name.endswith(".whl") else expected_root + "/src/"
                expected_path = f"{import_root}dex_connectors/{import_package}/dex-connector.json"
                if connector_manifest_path != expected_path:
                    raise ValueError(f"{asset.name} dex-connector.json must be at {expected_path}")


def expected_language_artifact_names(language: str, package: str, version: str) -> list[str]:
    """Returns the sorted release archive names of a Java or Rust package at version."""
    expected_version = version.removeprefix("v")
    if language == "java":
        group_id, separator, artifact_id = package.partition(":")
        if separator != ":" or group_id != JAVA_GROUP_ID or not artifact_id:
            raise ValueError(f"Java package must be a {JAVA_GROUP_ID}:<artifactId> coordinate, not {package}")
        return sorted([f"{artifact_id}-{expected_version}.jar", f"{artifact_id}-{expected_version}-sources.jar"])
    if language == "rust":
        return [f"{package}-{expected_version}.crate"]
    raise ValueError(f"unsupported language: {language}")


def verify_java_or_rust_artifacts(language: str, package: str, version: str, assets: list[Path]) -> None:
    """Check a Java jar and sources jar, or a Rust .crate, against the planned package and version.

    The main jar carries dex-connector.json at META-INF/dex-connectors/<connector directory>/; a crate carries it
    at its root. Either file must name the planned package and version.
    """
    expected_version = version.removeprefix("v")
    expected_names = expected_language_artifact_names(language, package, version)
    if sorted(asset.name for asset in assets) != expected_names:
        raise ValueError(f"language release artifacts must be exactly {expected_names}")
    if len({asset.parent.resolve() for asset in assets}) != 1:
        raise ValueError("language release artifacts must share a directory")
    entries = [path for path in assets[0].parent.iterdir() if path.is_file() or path.is_symlink()]
    if any(path.is_symlink() for path in entries):
        raise ValueError("language release directory contains non-regular files")
    release_names = (set(expected_names) | {name + ".sha256" for name in expected_names}
                     | {"language-release.json", "language-release.json.sha256"})
    if {path.name for path in entries} not in (set(expected_names), release_names):
        raise ValueError("language release directory contains unexpected files")
    for asset in assets:
        if language == "rust":
            verify_crate_archive(asset, package, expected_version)
            continue
        with zipfile.ZipFile(asset) as archive:
            archive_entries = archive.infolist()
            names = [entry.filename for entry in archive_entries]
            if len(set(names)) != len(names) or any(not safe_archive_path(name) for name in names):
                raise ValueError(f"{asset.name} has duplicate or unsafe paths")
            if any(stat.S_IFMT(entry.external_attr >> 16) == stat.S_IFLNK for entry in archive_entries):
                raise ValueError(f"{asset.name} contains a symbolic link")
            if asset.name.endswith("-sources.jar"):
                continue
            manifests = [name for name in names
                         if re.fullmatch(r"META-INF/dex-connectors/[a-z0-9-]+(?:/[a-z0-9-]+)*/dex-connector\.json", name)]
            if len(manifests) != 1:
                raise ValueError(f"{asset.name} must contain one META-INF/dex-connectors/<connector directory>/dex-connector.json")
            connector_directory = verify_packaged_connector_directory(archive.read(manifests[0]), language, package,
                                                                      expected_version)
            expected_path = f"META-INF/dex-connectors/{connector_directory}/dex-connector.json"
            if manifests[0] != expected_path:
                raise ValueError(f"{asset.name} dex-connector.json must be at {expected_path}")


def verify_crate_archive(asset: Path, crate_name: str, expected_version: str) -> None:
    """Check a .crate's paths, its Cargo.toml identity, and its root dex-connector.json."""
    expected_root = f"{crate_name}-{expected_version}"
    with tarfile.open(asset, "r:gz") as archive:
        members = archive.getmembers()
        names = [member.name for member in members]
        if (len(set(names)) != len(names)
                or any(not safe_archive_path(name) or name.split("/")[0] != expected_root
                       or not (member.isfile() or member.isdir()) for name, member in zip(names, members))):
            raise ValueError(f"{asset.name} has duplicate, unsafe, or unexpected paths")
        cargo_toml = archive.extractfile(f"{expected_root}/Cargo.toml") if f"{expected_root}/Cargo.toml" in names else None
        if cargo_toml is None:
            raise ValueError(f"{asset.name} must contain {expected_root}/Cargo.toml")
        try:
            package = tomllib.loads(cargo_toml.read().decode("utf-8")).get("package", {})
        except (UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
            raise ValueError(f"{asset.name} Cargo.toml is unreadable") from error
        if (package.get("name"), package.get("version")) != (crate_name, expected_version):
            raise ValueError(f"{asset.name} identity {package.get('name')}@{package.get('version')} differs from "
                             f"planned {crate_name}@{expected_version}")
        _, manifest_bytes = read_archive_connector_manifest(
            archive, [name for name in names if name == f"{expected_root}/dex-connector.json"])
    verify_packaged_connector_directory(manifest_bytes, "rust", crate_name, expected_version)


def read_wheel_connector_manifest(archive: zipfile.ZipFile, names: list[str]) -> tuple[str, bytes]:
    matches = [name for name in names if re.fullmatch(r"dex_connectors/[^/]+/dex-connector\.json", name)]
    if len(matches) != 1:
        raise ValueError("wheel must contain one dex-connector.json inside its import package")
    return matches[0], archive.read(matches[0])


def read_archive_connector_manifest(archive: tarfile.TarFile, names: list[str]) -> tuple[str, bytes]:
    if len(names) != 1:
        raise ValueError("package archive must contain one dex-connector.json")
    try:
        member = archive.getmember(names[0])
    except KeyError as error:
        raise ValueError("package archive must contain one dex-connector.json") from error
    if not member.isfile():
        raise ValueError("dex-connector.json must be a regular file")
    content = archive.extractfile(member)
    if content is None:
        raise ValueError("dex-connector.json is unreadable")
    return names[0], content.read()


def verify_packaged_connector_manifest(contents: bytes, language: str, package: str, version: str) -> str:
    """Check a packaged dex-connector.json and return the Python import package of its connector."""
    return python_connector_import_package(verify_packaged_connector_directory(contents, language, package, version))


def verify_packaged_connector_directory(contents: bytes, language: str, package: str, version: str) -> str:
    """Check a packaged dex-connector.json identity and return its connector directory below connectors/."""
    try:
        document = json.loads(contents)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("dex-connector.json is invalid JSON") from error
    identity = document.get("package") if isinstance(document, dict) else None
    expected_ecosystem = LANGUAGE_PACKAGE_ECOSYSTEMS[language]
    if not isinstance(identity, dict) or identity.get("ecosystem") != expected_ecosystem or \
            identity.get("name") != package or identity.get("version") != version:
        raise ValueError(f"dex-connector.json package identity must equal {expected_ecosystem}:{package}@{version}")
    release_tag = document.get("releaseTag")
    match = re.fullmatch(r"connectors/([a-z0-9-]+(?:/[a-z0-9-]+)*)/go/v[0-9]+\.[0-9]+\.[0-9]+", release_tag) \
        if isinstance(release_tag, str) else None
    if match is None:
        raise ValueError("dex-connector.json releaseTag must name a stable Go connector release")
    return match.group(1)


def python_connector_import_package(connector_directory: str) -> str:
    """Map a connector directory to its valid Python import package."""
    import_package = re.sub(r"[/\-]", "_", connector_directory)
    return "_" + import_package if import_package[0].isdigit() else import_package


def python_distribution_filename(package: str) -> str:
    return re.sub(r"[-_.]+", "_", package).lower()


def safe_archive_path(name: str) -> bool:
    parts = name.rstrip("/").split("/")
    return bool(name) and not name.startswith("/") and "\\" not in name and all(part not in {"", ".", ".."} for part in parts)


def npm_tarball_identity(tarball: Path) -> tuple[str, str]:
    """Read the sole package manifest only after validating every npm archive entry."""
    with tarfile.open(tarball, "r:gz") as archive:
        members = archive.getmembers()
        names = [member.name for member in members]
        if (len(set(names)) != len(names) or
            any(not safe_archive_path(name) or (name != "package" and not name.startswith("package/")) or
                (name == "package" and not member.isdir()) or
                not (member.isfile() or member.isdir()) for name, member in zip(names, members))):
            raise ValueError("npm tarball has duplicate, unsafe, or unexpected paths")
        package_json = [member for member in members if member.name == "package/package.json" and member.isfile()]
        if len(package_json) != 1:
            raise ValueError("npm tarball must contain one package/package.json")
        manifest = archive.extractfile(package_json[0])
        if manifest is None:
            raise ValueError("npm package manifest is unreadable")
        identity = json.load(manifest)
        if not isinstance(identity, dict) or not isinstance(identity.get("name"), str) or not isinstance(identity.get("version"), str):
            raise ValueError("npm package manifest has no name or version")
        return identity["name"], identity["version"]


class PyPIReleasePending(ValueError):
    """The just-published PyPI release or one of its files is not visible yet."""


def verify_pypi_artifacts(
    package: str, version: str, assets: list[Path], require_all: bool = False, wait_seconds: int = 0
) -> None:
    """Compare local distributions with PyPI, waiting only for post-publish visibility when requested."""
    if wait_seconds < 0 or (wait_seconds and not require_all):
        raise ValueError("PyPI visibility waiting requires --require-all and nonnegative seconds")
    deadline = time.monotonic() + wait_seconds
    while True:
        try:
            request_timeout = min(15, max(0.1, deadline - time.monotonic())) if wait_seconds else 15
            verify_pypi_artifacts_once(package, version, assets, require_all, request_timeout)
            return
        except PyPIReleasePending as error:
            if not wait_seconds:
                raise
            remaining_seconds = deadline - time.monotonic()
            if remaining_seconds <= 0:
                raise ValueError(f"PyPI release did not become visible within {wait_seconds}s: {error}") from error
            time.sleep(min(5, remaining_seconds))


def verify_pypi_artifacts_once(
    package: str, version: str, assets: list[Path], require_all: bool, request_timeout: float
) -> None:
    public_version = version.removeprefix("v").replace("-rc.", "rc")
    url = f"https://pypi.org/pypi/{urllib.parse.quote(package, safe='')}/{urllib.parse.quote(public_version, safe='')}/json"
    try:
        with urllib.request.urlopen(url, timeout=request_timeout) as response:
            release = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404 and not require_all:
            return
        if error.code == 404 or error.code == 429 or 500 <= error.code <= 599:
            raise PyPIReleasePending(f"PyPI release lookup failed: HTTP {error.code}") from error
        raise ValueError(f"PyPI release lookup failed: HTTP {error.code}") from error
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise PyPIReleasePending(f"PyPI release lookup failed: {error}") from error
    published = {entry["filename"]: entry["digests"]["sha256"] for entry in release["urls"]}
    for asset in assets:
        digest = published.get(asset.name)
        if digest is None:
            if require_all:
                raise PyPIReleasePending(f"PyPI release is missing {asset.name}")
            continue
        if digest != hashlib.sha256(asset.read_bytes()).hexdigest():
            raise ValueError(f"PyPI artifact {asset.name} has different SHA256 from the local release")


PYTHON_SDK_DISTRIBUTION = "dex-connectors-sdk"
PYTHON_SDK_SEMANTIC_VERSION = r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
PYTHON_SDK_EXACT_REQUIREMENT = re.compile(r"dex-connectors-sdk==" + PYTHON_SDK_SEMANTIC_VERSION)
# A floor of 1.0.0 or later cannot satisfy <1; SDK v1 needs a tooling change to the accepted bound.
PYTHON_SDK_FLOOR_REQUIREMENT = re.compile(r"dex-connectors-sdk>=(0)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*),<1")
PYTHON_DISTRIBUTION_NAME = re.compile(r"\s*([A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)")
# The first dex-connectors-sdk release with Trigger bindings, inbox delivery, and webhook endpoints.
PYTHON_TRIGGER_SDK_FLOOR = (0, 11, 0)


@dataclass(frozen=True)
class PythonSDKRequirement:
    """The SDK release a connector package requires: an exact pin, or its lowest tested floor."""

    version: str
    is_floor: bool


def python_package_dependencies(pyproject: dict) -> list[str]:
    """Return a pyproject's runtime, optional, and dependency-group requirements."""
    project = pyproject.get("project", {})
    dependencies = list(project.get("dependencies", []))
    for optional in project.get("optional-dependencies", {}).values():
        dependencies.extend(optional)
    for group in pyproject.get("dependency-groups", {}).values():
        dependencies.extend(group)
    return dependencies


def parse_python_sdk_requirement(component_path: str, dependencies: list[str]) -> PythonSDKRequirement:
    """Return the package's one SDK requirement: `==X.Y.Z` (legacy) or `>=X.Y.Z,<1`, written without spaces."""
    sdk_dependencies = [dependency for dependency in dependencies if is_python_sdk_dependency(dependency)]
    if len(sdk_dependencies) != 1:
        raise ValueError(f"{component_path} must require {PYTHON_SDK_DISTRIBUTION} exactly once, "
                         f"found {len(sdk_dependencies)}")
    dependency = sdk_dependencies[0]
    if match := PYTHON_SDK_EXACT_REQUIREMENT.fullmatch(dependency):
        return PythonSDKRequirement(".".join(match.groups()), is_floor=False)
    if match := PYTHON_SDK_FLOOR_REQUIREMENT.fullmatch(dependency):
        return PythonSDKRequirement(".".join(match.groups()), is_floor=True)
    raise ValueError(f"{component_path} must require {PYTHON_SDK_DISTRIBUTION}>=X.Y.Z,<1 "
                     f"(or a legacy {PYTHON_SDK_DISTRIBUTION}==X.Y.Z), not {dependency!r}")


def is_python_sdk_dependency(dependency: str) -> bool:
    match = PYTHON_DISTRIBUTION_NAME.match(dependency) if isinstance(dependency, str) else None
    return match is not None and re.sub(r"[-_.]+", "-", match.group(1)).lower() == PYTHON_SDK_DISTRIBUTION


def validate_python_sdk_lock_at_floor(path: Path, requirement: PythonSDKRequirement) -> None:
    """Require uv.lock to resolve the SDK floor, so the locked test run proves the floor works."""
    lock_path = path / "uv.lock"
    if not lock_path.is_file():
        raise ValueError(f"{path} must contain uv.lock")
    locked_versions = [package.get("version") for package in tomllib.loads(lock_path.read_text(encoding="utf-8")).get("package", [])
                       if package.get("name") == PYTHON_SDK_DISTRIBUTION]
    if locked_versions != [requirement.version]:
        raise ValueError(f"{lock_path} must lock {PYTHON_SDK_DISTRIBUTION} at its floor {requirement.version}, "
                         f"found {locked_versions}; run uv lock --upgrade-package "
                         f"{PYTHON_SDK_DISTRIBUTION}=={requirement.version}")


def validate_python_trigger_sdk_floor(path: Path, requirement: PythonSDKRequirement) -> None:
    """Reject a Trigger-declaring Python package whose SDK requirement allows a release without Triggers."""
    connector_manifest_path = language_connector_manifest_path(path, "python")
    if not connector_manifest_path.is_file():
        return
    document = json.loads(connector_manifest_path.read_text(encoding="utf-8"))
    factories = document.get("factories") if isinstance(document, dict) else None
    declares_trigger = isinstance(factories, list) and any(
        isinstance(factory, dict) and factory.get("kind") == "trigger" for factory in factories
    )
    if declares_trigger and tuple(int(part) for part in requirement.version.split(".")) < PYTHON_TRIGGER_SDK_FLOOR:
        raise ValueError(f"Python Trigger packages require {PYTHON_SDK_DISTRIBUTION}>=0.11.0")


def validate_language_package(
    component_path: str, language: str, lookup: DependencyReleaseLookup, require_go_release: bool = True,
    allow_pending_go_release: bool = False, allow_pending_sdk_release: bool = False,
) -> str:
    """Require a registry-ready package whose SDK requirement names a released SDK version.

    A Python package requires the SDK as a legacy exact pin or a version floor; see
    parse_python_sdk_requirement. A TypeScript package names one version, optionally with >=, ^, or ~.
    A Java package sets dexConnectorsSdkVersion=X.Y.Z in gradle.properties. A Rust package requires
    dex-connectors-sdk = "=X.Y.Z" in [dependencies].

    allow_pending_sdk_release lets a Java or Rust package require an SDK tag that does not exist yet when it
    names the in-repository SDK version; an existing tag keeps every release check. Returns the SDK tag.
    """
    tag, _ = validate_language_package_sdk(component_path, language, lookup, require_go_release,
                                           allow_pending_go_release, allow_pending_sdk_release)
    return tag


def validate_language_package_build_mode(
    component_path: str, language: str, lookup: DependencyReleaseLookup, require_go_release: bool,
    allow_pending_go_release: bool, allow_pending_sdk_release: bool,
) -> str:
    """Run validate_language_package and return the package's SDK build mode; see language_sdk_build_mode."""
    _, is_pending = validate_language_package_sdk(component_path, language, lookup, require_go_release,
                                                  allow_pending_go_release, allow_pending_sdk_release)
    return language_sdk_build_mode(Path(component_path), language, is_pending)


def validate_language_package_sdk(
    component_path: str, language: str, lookup: DependencyReleaseLookup, require_go_release: bool,
    allow_pending_go_release: bool, allow_pending_sdk_release: bool,
) -> tuple[str, bool]:
    """Run validate_language_package and return the SDK tag and whether that SDK release is pending."""
    path = Path(component_path)
    if language == "python":
        manifest = tomllib.loads((path / "pyproject.toml").read_text(encoding="utf-8"))
        if manifest.get("tool", {}).get("uv", {}).get("sources"):
            raise ValueError("Python package cannot use tool.uv.sources overrides")
        dependencies = python_package_dependencies(manifest)
        sdk_name = PYTHON_SDK_DISTRIBUTION
        sdk_requirement = parse_python_sdk_requirement(component_path, dependencies)
        validate_python_trigger_sdk_floor(path, sdk_requirement)
        if sdk_requirement.is_floor:
            validate_python_sdk_lock_at_floor(path, sdk_requirement)
        sdk_versions = [sdk_requirement.version]
        if any(re.search(r"(?:file:|git\+|git@|https?://|ssh://|\.\./|workspace:|path\s*=)", dependency, re.IGNORECASE) for dependency in dependencies):
            raise ValueError("Python package cannot use path, file, git, or workspace dependencies")
        tag_prefix = "sdkpython/"
    elif language == "typescript":
        package_json = path / "package.json"
        manifest = json.loads(package_json.read_text(encoding="utf-8"))
        validate_npm_publish_manifest(package_json, manifest)
        dependency_groups = [manifest.get(name, {}) for name in ("dependencies", "optionalDependencies", "peerDependencies", "devDependencies", "overrides")]
        if any(re.search(r"^(?:file:|link:|git(?:\+|:)|git@|github:|https?://|ssh://|workspace:|\.\.?/)", value, re.IGNORECASE)
               for group in dependency_groups for value in group.values()):
            raise ValueError("TypeScript package cannot use path, file, git, or workspace dependencies")
        dependencies = {name: value for group in dependency_groups[:3] for name, value in group.items()}
        sdk_name = "@superdurable/connectors-sdk"
        sdk_version = dependencies.get(sdk_name, "")
        match = re.fullmatch(r"(?:>=|\^|~)?([0-9]+\.[0-9]+\.[0-9]+)", sdk_version)
        sdk_versions = [match.group(1)] if match else []
        tag_prefix = "sdkts/"
    elif language == "java":
        sdk_name = f"{JAVA_GROUP_ID}:{JAVA_SDK_ARTIFACT_ID}"
        sdk_versions = java_sdk_requirement_versions(path)
        tag_prefix = "sdkjava/"
    elif language == "rust":
        sdk_name = RUST_SDK_CRATE
        sdk_versions = rust_sdk_requirement_versions(path)
        tag_prefix = "sdkrust/"
    else:
        raise ValueError(f"unsupported language: {language}")
    if len(sdk_versions) != 1:
        raise ValueError(f"{component_path} must require one {sdk_name} release")
    tag = tag_prefix + "v" + sdk_versions[0]
    is_pending = allow_pending_sdk_release and language in PENDING_SDK_RELEASE_LANGUAGES and \
        is_sdk_release_pending(tag, language, lookup)
    if is_pending:
        print(f"{component_path}: required SDK release {tag} is pending; it names the in-repository SDK version",
              file=sys.stderr)
    else:
        if not lookup.has_tag(tag) or not lookup.is_tag_reachable_from_main(tag):
            raise ValueError(f"required SDK release tag is missing or not on main: {tag}")
        if "language-release.json" not in lookup.release_asset_names(tag):
            raise ValueError(f"required SDK GitHub release is missing: {tag}")
        if not lookup.is_language_sdk_published(language, sdk_versions[0]):
            raise ValueError(f"required SDK version is not published in the registry: {tag}")
    validate_language_connector_release(path, language, lookup, require_go_release, allow_pending_go_release)
    return tag, is_pending


def language_sdk_build_mode(path: Path, language: str, is_sdk_release_pending_now: bool) -> str:
    """Return whether CI builds the package against the registry SDK or the in-repository SDK source.

    A Java package builds against the in-repository source only while its SDK release is pending. A Rust package
    follows its Cargo.lock, which must lock a pending SDK without a registry source.
    """
    if language == "rust":
        lock_path = path / "Cargo.lock"
        uses_path_sdk = rust_lock_uses_path_sdk(lock_path.read_text(encoding="utf-8"), str(lock_path))
        if is_sdk_release_pending_now and not uses_path_sdk:
            raise ValueError(f"{lock_path} locks {RUST_SDK_CRATE} from a registry before its release")
        return SDK_BUILD_MODE_IN_REPOSITORY if uses_path_sdk else SDK_BUILD_MODE_REGISTRY
    return SDK_BUILD_MODE_IN_REPOSITORY if is_sdk_release_pending_now else SDK_BUILD_MODE_REGISTRY


def rust_lock_uses_path_sdk(lock_text: str, lock_name: str = "Cargo.lock") -> bool:
    """Return True when Cargo.lock text locks dex-connectors-sdk as a path patch does, False when from crates.io.

    Any other SDK source, or a lockfile whose package array or entries have the wrong TOML types, raises ValueError
    naming lock_name and the field.
    """
    packages = tomllib.loads(lock_text).get("package", [])
    if not isinstance(packages, list):
        raise ValueError(f"{lock_name}: package must be an array of tables")
    sdk_sources: list[str | None] = []
    for index, package in enumerate(packages):
        if not isinstance(package, dict):
            raise ValueError(f"{lock_name}: package[{index}] must be a table")
        if package.get("name") != RUST_SDK_CRATE:
            continue
        source = package.get("source")
        if source is not None and not isinstance(source, str):
            raise ValueError(f"{lock_name}: package[{index}].source must be a string")
        if source is not None and source not in CRATES_IO_LOCK_SOURCES:
            raise ValueError(f"{lock_name}: package[{index}].source locks {RUST_SDK_CRATE} from {source!r}, "
                             "not crates.io or a path")
        sdk_sources.append(source)
    if not sdk_sources:
        raise ValueError(f"{lock_name} does not lock {RUST_SDK_CRATE}")
    return None in sdk_sources


def toml_basic_string(value: str) -> str:
    """Quote value as a TOML basic string, keeping non-ASCII text as UTF-8 and escaping the DEL TOML forbids."""
    return json.dumps(value, ensure_ascii=False).replace("\x7f", "\\u007f")


def read_working_tree_file(path: str) -> str:
    """Read a repository-relative file from the current directory, the repository root."""
    return Path(path).read_text(encoding="utf-8")


def git_revision_file_reader(revision: str):
    """Return a reader of repository-relative files as they are at a git revision."""
    def read_revision_file(path: str) -> str:
        result = git("show", f"{revision}:{path}", check=False)
        if result.returncode != 0:
            raise ValueError(f"cannot read {path} at {revision}: {result.stderr.strip()}")
        return result.stdout
    return read_revision_file


def java_or_rust_sdk_release_tag(package_path: str, language: str, read_source_file=read_working_tree_file) -> str:
    """Return the sdkjava/vX.Y.Z or sdkrust/vX.Y.Z tag that a Java or Rust package requires."""
    if language == "java":
        sdk_version = parse_java_package_properties(
            read_source_file(f"{package_path}/gradle.properties")).get("dexConnectorsSdkVersion", "")
        sdk_versions = [sdk_version] if re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", sdk_version) else []
    elif language == "rust":
        sdk_versions = rust_manifest_sdk_requirement_versions(
            tomllib.loads(read_source_file(f"{package_path}/Cargo.toml")), f"{package_path}/Cargo.toml")
    else:
        raise ValueError(f"not a Java or Rust package language: {language}")
    if len(sdk_versions) != 1:
        raise ValueError(f"{package_path} must require one {language} SDK release")
    return LANGUAGE_SDK_TAG_PREFIXES[language] + "v" + sdk_versions[0]


def is_sdk_release_pending(tag: str, language: str, lookup: DependencyReleaseLookup) -> bool:
    """Return whether the SDK tag does not exist yet and names the version the in-repository SDK releases next.

    The in-repository SDK is always the current directory's, the planned checkout, even for a package read from an
    older tag, so a historical SDK version that main moved past never stays pending.
    """
    if lookup.has_tag(tag):
        return False
    return sdk_tag_names_in_repository_version(tag, language)


def sdk_tag_names_in_repository_version(tag: str, language: str) -> bool:
    """Return whether tag is sdkjava/vX.Y.Z or sdkrust/vX.Y.Z for the planned checkout's in-repository SDK version."""
    return tag == LANGUAGE_SDK_TAG_PREFIXES[language] + "v" + read_in_repository_sdk_version(language)


def read_in_repository_sdk_version(language: str, read_source_file=read_working_tree_file) -> str:
    """Return the version the in-repository Java or Rust SDK source releases next.

    sdkjava/build.gradle names it as its X.Y.Z-SNAPSHOT releaseVersion default; sdkrust/Cargo.toml as its package
    version. A missing or ambiguous declaration raises ValueError.
    """
    if language == "java":
        versions = JAVA_SDK_SNAPSHOT_VERSION_PATTERN.findall(read_source_file("sdkjava/build.gradle"))
        if len(versions) != 1:
            raise ValueError("sdkjava/build.gradle must declare one X.Y.Z-SNAPSHOT releaseVersion default")
        return versions[0]
    if language == "rust":
        package = tomllib.loads(read_source_file("sdkrust/Cargo.toml")).get("package")
        version = package.get("version") if isinstance(package, dict) else None
        if not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
            raise ValueError("sdkrust/Cargo.toml has no X.Y.Z package version")
        return version
    raise ValueError(f"only Java and Rust packages may require a pending SDK release, not {language}")


def java_sdk_requirement_versions(path: Path) -> list[str]:
    """Return the exact dexConnectorsSdkVersion=X.Y.Z of a Java package; anything else returns no version."""
    sdk_version = java_package_properties(path).get("dexConnectorsSdkVersion", "")
    return [sdk_version] if re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", sdk_version) else []


def rust_sdk_requirement_versions(path: Path) -> list[str]:
    """Return the exact =X.Y.Z dex-connectors-sdk requirement of a Rust package; anything else returns no version.

    A path, git, or workspace source fails, because crates.io rejects a published crate that depends on one.
    """
    manifest_path = path / "Cargo.toml"
    return rust_manifest_sdk_requirement_versions(tomllib.loads(manifest_path.read_text(encoding="utf-8")),
                                                  str(manifest_path))


def rust_manifest_sdk_requirement_versions(manifest: dict, manifest_name: str = "Cargo.toml") -> list[str]:
    """Apply rust_sdk_requirement_versions to a parsed Cargo.toml.

    A dependency table, target, or target table with a non-table TOML type raises ValueError naming
    manifest_name and the field.
    """
    dependency_table_names = ("dependencies", "dev-dependencies", "build-dependencies")
    tables = [rust_manifest_table(manifest, name, manifest_name) for name in dependency_table_names]
    targets = rust_manifest_table(manifest, "target", manifest_name)
    for target_name, target in targets.items():
        if not isinstance(target, dict):
            raise ValueError(f"{manifest_name}: target.{target_name} must be a table")
        tables.extend(rust_manifest_table(target, name, f"{manifest_name}: target.{target_name}")
                      for name in dependency_table_names)
    if "patch" in manifest or any(isinstance(requirement, dict) and ({"path", "git"} & requirement.keys()
                                                                     or requirement.get("workspace") is True)
                                  for table in tables for requirement in table.values()):
        raise ValueError("Rust package cannot use path, git, workspace, or patch dependencies")
    requirement = tables[0].get(RUST_SDK_CRATE)
    if isinstance(requirement, dict):
        requirement = requirement.get("version")
    match = re.fullmatch(r"=([0-9]+\.[0-9]+\.[0-9]+)", requirement) if isinstance(requirement, str) else None
    return [match.group(1)] if match else []


def rust_manifest_table(table: dict, key: str, location: str) -> dict:
    """Return table[key] as a table, an empty table when absent; another TOML type raises ValueError."""
    value = table.get(key, {})
    if not isinstance(value, dict):
        raise ValueError(f"{location}: {key} must be a table")
    return value


def validate_language_connector_release(
    path: Path, language: str, lookup: DependencyReleaseLookup, require_completed_release: bool = True,
    allow_pending_go_release: bool = False,
) -> None:
    connector_manifest_path = language_connector_manifest_path(path, language)
    if not connector_manifest_path.is_file():
        raise ValueError(f"{path} must contain generated {connector_manifest_path}")
    document = json.loads(connector_manifest_path.read_text(encoding="utf-8"))
    package_identity = document.get("package") if isinstance(document, dict) else None
    expected_ecosystem = LANGUAGE_PACKAGE_ECOSYSTEMS[language]
    if not isinstance(package_identity, dict) or package_identity.get("ecosystem") != expected_ecosystem or \
            package_identity.get("name") != module_path(path) or \
            package_identity.get("version") != declared_package_version(path):
        raise ValueError(f"{connector_manifest_path} package identity differs from {path} package metadata")
    release_tag = document.get("releaseTag") if isinstance(document, dict) else None
    connector_path = "/".join(path.parts[path.parts.index("connectors") + 1:-1])
    if not isinstance(release_tag, str) or not re.fullmatch(
        r"connectors/" + re.escape(connector_path) + r"/go/v[0-9]+\.[0-9]+\.[0-9]+", release_tag
    ):
        raise ValueError(f"{connector_manifest_path} releaseTag must name its Go connector release")
    source_manifest = path.parent / "connector.yaml"
    if not source_manifest.is_file():
        raise ValueError(f"{path} requires {source_manifest}")
    validate_language_capability_coverage(source_manifest, language, document)
    if allow_pending_go_release:
        version_match = re.search(r"(?m)^  version: (v[0-9]+\.[0-9]+\.[0-9]+)$",
                                  source_manifest.read_text(encoding="utf-8"))
        if version_match is None or not VERSION_PATTERN.fullmatch(version_match.group(1)):
            raise ValueError(f"{source_manifest} has no stable metadata.version")
        expected_tag = f"connectors/{connector_path}/go/{version_match.group(1)}"
        if release_tag != expected_tag:
            raise ValueError(f"{connector_manifest_path} releaseTag must equal current Go connector tag {expected_tag}")
    if not require_completed_release:
        return
    if not lookup.has_tag(release_tag):
        if allow_pending_go_release:
            return
        raise ValueError(f"required Go connector release tag is missing: {release_tag}")
    if not lookup.is_tag_reachable_from_main(release_tag):
        raise ValueError(f"required Go connector release is not reachable from main: {release_tag}")
    assets = lookup.release_asset_names(release_tag, allow_missing=True) if allow_pending_go_release else lookup.release_asset_names(release_tag)
    if CONNECTOR_RELEASE_COMPLETE_ASSET not in assets and not allow_pending_go_release:
        raise ValueError(f"required Go connector release is incomplete: {release_tag} has no {CONNECTOR_RELEASE_COMPLETE_ASSET} asset")


def validate_language_capability_coverage(source_manifest: Path, language: str, document: dict) -> None:
    """Check declared Step coverage before a language package is released."""
    operations, triggers = read_declared_language_capabilities(source_manifest, language)
    factories = document.get("factories")
    if not isinstance(factories, list) or any(not isinstance(factory, dict) for factory in factories):
        raise ValueError("dex-connector.json factories must be a list")
    factory_operations = [factory.get("operationId") for factory in factories if factory.get("kind") != "trigger"]
    if any(not isinstance(operation, str) for operation in factory_operations):
        raise ValueError("dex-connector.json factories must name operation IDs")
    if len(set(factory_operations)) != len(factory_operations) or set(factory_operations) != operations:
        raise ValueError(f"{language} declared operations differ from dex-connector.json factories")
    factory_triggers = [factory.get("triggerName") for factory in factories if factory.get("kind") == "trigger"]
    if any(not isinstance(trigger, str) for trigger in factory_triggers):
        raise ValueError("dex-connector.json Trigger factories must name Triggers")
    if len(set(factory_triggers)) != len(factory_triggers) or set(factory_triggers) != triggers:
        raise ValueError(f"{language} declared Triggers differ from dex-connector.json Trigger factories")


def read_declared_language_capabilities(source_manifest: Path, language: str) -> tuple[set[str], set[str]]:
    repository_root = next((parent for parent in source_manifest.resolve().parents
                            if (parent / "cmd/connectorctl/main.go").is_file()), None)
    if repository_root is None:
        raise ValueError(f"connectorctl is unavailable for {source_manifest}")
    result = subprocess.run(
        ["go", "run", "./cmd/connectorctl", "language-capabilities", str(source_manifest.resolve()), language],
        cwd=repository_root, env={**os.environ, "GOWORK": "off"}, capture_output=True, text=True, check=False,
    )
    if result.returncode != 0:
        raise ValueError(f"connectorctl could not validate language capabilities: {result.stderr.strip()}")
    try:
        declared = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise ValueError("connectorctl returned invalid language capabilities JSON") from error
    if not isinstance(declared, dict) or not all(isinstance(declared.get(field), list) and
            all(isinstance(name, str) for name in declared[field]) for field in ("operations", "triggers")):
        raise ValueError("connectorctl returned invalid language capability lists")
    return set(declared["operations"]), set(declared["triggers"])


def stamp_language_candidate_connector_manifest(path: Path, language: str, candidate_version: str) -> None:
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+-rc\.[1-9][0-9]*", candidate_version):
        raise ValueError(f"invalid language candidate version: {candidate_version}")
    connector_manifest_path = language_connector_manifest_path(path, language)
    if not connector_manifest_path.is_file():
        raise ValueError(f"{path} must contain generated {connector_manifest_path}")
    document = json.loads(connector_manifest_path.read_text(encoding="utf-8"))
    stable_version = candidate_version.removeprefix("v").split("-rc.", 1)[0]
    package_identity = document.get("package") if isinstance(document, dict) else None
    if not isinstance(package_identity, dict) or package_identity.get("version") != stable_version:
        raise ValueError(f"{connector_manifest_path} package.version must equal {stable_version} before candidate build")
    package_identity["version"] = (candidate_version.removeprefix("v").replace("-rc.", "rc")
                                   if language == "python" else candidate_version.removeprefix("v"))
    connector_manifest_path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def stamp_package_candidate_version(path: Path, language: str, candidate_version: str) -> None:
    """Rewrite a Java or Rust package's own version to a release candidate before its candidate build.

    Java changes the version= line of gradle.properties. Rust changes [package] version in Cargo.toml and the
    locked version of the crate itself in Cargo.lock, so cargo package --locked still accepts the lock file.
    """
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+-rc\.[1-9][0-9]*", candidate_version):
        raise ValueError(f"invalid language candidate version: {candidate_version}")
    version = candidate_version.removeprefix("v")
    stable_version = version.split("-rc.", 1)[0]
    if declared_package_version(path) != stable_version:
        raise ValueError(f"{path} package version must equal {stable_version} before candidate build")
    if language == "java":
        stamp_first_matching_line(path / "gradle.properties", None, r"(\s*version\s*=\s*)\S+(\s*)", version)
        return
    if language != "rust":
        raise ValueError(f"candidate version stamping supports Java and Rust, not {language}")
    crate_name = module_path(path)
    stamp_first_matching_line(path / "Cargo.toml", "[package]", r'(\s*version\s*=\s*")[^"]+("\s*(?:#.*)?)', version)
    lock_text = (path / "Cargo.lock").read_text(encoding="utf-8")
    blocks = lock_text.split("\n[[package]]\n")
    root_blocks = [index for index, block in enumerate(blocks)
                   if f'\nname = "{crate_name}"\n' in "\n" + block + "\n" and "\nsource = " not in "\n" + block]
    if len(root_blocks) != 1:
        raise ValueError(f"{path}/Cargo.lock must lock root crate {crate_name} once, found {len(root_blocks)}")
    blocks[root_blocks[0]] = re.sub(r'(?m)^version = "[^"]+"$', f'version = "{version}"', blocks[root_blocks[0]], count=1)
    (path / "Cargo.lock").write_text("\n[[package]]\n".join(blocks), encoding="utf-8")


def stamp_first_matching_line(file_path: Path, section: str | None, pattern: str, value: str) -> None:
    """Replace the value between pattern's two groups on its one matching line, optionally inside one TOML table."""
    lines = file_path.read_text(encoding="utf-8").splitlines(keepends=True)
    is_in_section = section is None
    matches = 0
    for index, line in enumerate(lines):
        stripped = line.strip()
        if section is not None and stripped.startswith("["):
            is_in_section = stripped == section
        if not is_in_section:
            continue
        body = line.rstrip("\n")
        if match := re.fullmatch(pattern, body):
            lines[index] = match.group(1) + value + match.group(2) + line[len(body):]
            matches += 1
    if matches != 1:
        raise ValueError(f"{file_path} must declare one package version, found {matches}")
    file_path.write_text("".join(lines), encoding="utf-8")


def language_connector_manifest_path(path: Path, language: str) -> Path:
    if "connectors" not in path.parts or path.name != language:
        raise ValueError(f"language connector package is outside connectors/: {path}")
    connector_directory = "/".join(path.parts[path.parts.index("connectors") + 1:-1])
    if not connector_directory:
        raise ValueError(f"language connector package is outside connectors/: {path}")
    if language == "python":
        import_package = python_connector_import_package(connector_directory)
        return path / "src" / "dex_connectors" / import_package / "dex-connector.json"
    if language in {"typescript", "rust"}:
        return path / "dex-connector.json"
    if language == "java":
        return path / "src" / "main" / "resources" / "META-INF" / "dex-connectors" / connector_directory / "dex-connector.json"
    raise ValueError(f"unsupported language: {language}")


def validate_connector(component_path: str, sdk_module: str, lookup: DependencyReleaseLookup) -> tuple[str, ...]:
    """Validates a connector's library dependencies and returns their release tags, SDK first."""
    path = Path(component_path)
    if not (path / "go.mod").is_file():
        raise ValueError(f"connector is not a Go module: {component_path}")
    environment = dict(os.environ)
    environment["GOWORK"] = "off"
    result = subprocess.run(
        ("go", "mod", "edit", "-json"),
        cwd=path,
        env=environment,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if result.returncode != 0:
        # Go rejects branch and commit versions here, so its message names the requirement.
        raise ValueError(f"cannot read {path / 'go.mod'}: {result.stderr.strip()}")
    module = json.loads(result.stdout)
    if module.get("Replace"):
        raise ValueError("connector modules cannot contain replace directives")
    requirements = module.get("Require") or []
    sdk_requirements = [requirement for requirement in requirements if requirement.get("Path") == sdk_module]
    if len(sdk_requirements) != 1:
        raise ValueError(f"connector must require exactly one {sdk_module} version")
    sdk_version = str(sdk_requirements[0].get("Version") or "")
    parse_version(sdk_version)
    sdk_tag = f"sdkgo/{sdk_version}"
    if not lookup.has_tag(sdk_tag):
        raise ValueError(f"connector SDK release tag is missing: {sdk_tag}")
    if not lookup.is_tag_reachable_from_main(sdk_tag):
        raise ValueError(f"connector SDK release is not reachable from main: {sdk_tag}")
    connector_dependencies: list[ConnectorDependency] = []
    for requirement in requirements:
        dependency_module = str(requirement.get("Path") or "")
        if dependency_module == sdk_module:
            continue
        if dependency_module.startswith(CONNECTOR_MODULE_PATH_PREFIX):
            dependency_version = str(requirement.get("Version") or "")
            dependency = ConnectorDependency(
                module_path=dependency_module,
                version=dependency_version,
                tag=connector_dependency_tag(dependency_module, dependency_version),
            )
            validate_connector_dependency_release(lookup, dependency.tag)
            connector_dependencies.append(dependency)
        elif dependency_module == LIBRARY_MODULE_PATH or dependency_module.startswith(f"{LIBRARY_MODULE_PATH}/"):
            raise ValueError(
                "connector modules may require only the SDK and released connector modules "
                f"from this repository: {dependency_module}"
            )
    download_without_changing_go_sum(lookup, path, sdk_module, sdk_version)
    for dependency in connector_dependencies:
        download_without_changing_go_sum(lookup, path, dependency.module_path, dependency.version)
    return (sdk_tag, *(dependency.tag for dependency in connector_dependencies))


def download_without_changing_go_sum(
    lookup: DependencyReleaseLookup, component_path: Path, module: str, version: str
) -> None:
    """Downloads inside the connector so Go checks committed go.sum hashes, and rejects any go.sum edit."""
    go_sum_path = component_path / "go.sum"
    original_go_sum = read_file_bytes_if_present(go_sum_path)
    try:
        lookup.download_module_directly(component_path, module, version)
    finally:
        has_go_sum_changed = read_file_bytes_if_present(go_sum_path) != original_go_sum
        if has_go_sum_changed:
            restore_file_bytes(go_sum_path, original_go_sum)
    if has_go_sum_changed:
        raise ValueError(f"{go_sum_path} is missing entries for {module}@{version}; run go mod tidy")


def read_file_bytes_if_present(path: Path) -> bytes | None:
    return path.read_bytes() if path.is_file() else None


def restore_file_bytes(path: Path, original: bytes | None) -> None:
    if original is None:
        path.unlink(missing_ok=True)
    else:
        path.write_bytes(original)


def connector_dependency_tag(dependency_module: str, version: str) -> str:
    try:
        major = parse_version(version)[0]
    except ValueError as error:
        raise ValueError(f"connector dependency {dependency_module} must pin a released version: {error}") from None
    directory = dependency_module.removeprefix(f"{LIBRARY_MODULE_PATH}/")
    if major >= 2:
        directory = directory.removesuffix(f"/v{major}")
    return f"{directory}/{version}"


def validate_connector_dependency_release(lookup: DependencyReleaseLookup, tag: str) -> None:
    if not lookup.has_tag(tag):
        raise ValueError(f"connector dependency release tag is missing: {tag}; release the dependency first")
    if not lookup.is_tag_reachable_from_main(tag):
        raise ValueError(f"connector dependency release is not reachable from main: {tag}")
    if CONNECTOR_RELEASE_COMPLETE_ASSET not in lookup.release_asset_names(tag):
        raise ValueError(
            f"connector dependency release is incomplete: {tag} has no {CONNECTOR_RELEASE_COMPLETE_ASSET} asset"
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    plan_parser = subparsers.add_parser("plan")
    plan_parser.add_argument("--component-path", required=True)
    plan_parser.add_argument("--tag-prefix", required=True)
    version_group = plan_parser.add_mutually_exclusive_group(required=True)
    version_group.add_argument("--bump")
    version_group.add_argument("--version")
    plan_parser.add_argument("--ref", default="")
    plan_parser.add_argument("--json-output", type=Path, required=True)
    plan_parser.add_argument("--github-output", type=Path, required=True)
    title_parser = subparsers.add_parser("release-title")
    title_parser.add_argument("--display-name", required=True)
    title_parser.add_argument("--language", choices=tuple(LANGUAGE_DISPLAY_NAMES), required=True)
    title_parser.add_argument("--version", required=True)
    notes_parser = subparsers.add_parser("notes")
    notes_parser.add_argument("--plan", type=Path, required=True)
    notes_parser.add_argument("--repository", required=True)
    notes_parser.add_argument("--output", type=Path, required=True)
    validate_parser = subparsers.add_parser("validate-connector")
    validate_parser.add_argument("--component-path", required=True)
    validate_parser.add_argument("--sdk-module", required=True)
    validate_parser.add_argument("--main-ref", default="origin/main")
    language_validate_parser = subparsers.add_parser("validate-language-package")
    language_validate_parser.add_argument("--component-path", required=True)
    language_validate_parser.add_argument("--language", choices=PACKAGE_LANGUAGES, required=True)
    language_validate_parser.add_argument("--main-ref", default="origin/main")
    language_validate_mode = language_validate_parser.add_mutually_exclusive_group()
    language_validate_mode.add_argument("--dry-run", action="store_true")
    language_validate_mode.add_argument("--allow-pending-go-release", action="store_true")
    language_validate_parser.add_argument("--allow-pending-sdk-release", action="store_true")
    language_validate_parser.add_argument("--print-sdk-build-mode", action="store_true",
                                          help="print registry or in-repository-sdk instead of the SDK tag")
    rust_build_mode_parser = subparsers.add_parser("rust-sdk-build-mode")
    rust_build_mode_parser.add_argument("--component-path", type=Path, required=True)
    cargo_patch_parser = subparsers.add_parser("cargo-sdk-patch-config")
    cargo_patch_parser.add_argument("--sdk-directory", type=Path, required=True)
    candidate_manifest_parser = subparsers.add_parser("stamp-language-candidate-manifest")
    candidate_manifest_parser.add_argument("--component-path", type=Path, required=True)
    candidate_manifest_parser.add_argument("--language", choices=PACKAGE_LANGUAGES, required=True)
    candidate_manifest_parser.add_argument("--version", required=True)
    candidate_version_parser = subparsers.add_parser("stamp-package-candidate-version")
    candidate_version_parser.add_argument("--component-path", type=Path, required=True)
    candidate_version_parser.add_argument("--language", choices=("java", "rust"), required=True)
    candidate_version_parser.add_argument("--version", required=True)
    manifest_parser = subparsers.add_parser("language-manifest")
    manifest_parser.add_argument("--output", type=Path, required=True)
    manifest_parser.add_argument("--language", choices=PACKAGE_LANGUAGES, required=True)
    manifest_parser.add_argument("--package", required=True)
    manifest_parser.add_argument("--version", required=True)
    manifest_parser.add_argument("--tag", required=True)
    manifest_parser.add_argument("--source-sha", required=True)
    manifest_parser.add_argument("--asset", type=Path, action="append", required=True)
    verify_parser = subparsers.add_parser("verify-language-artifacts")
    verify_parser.add_argument("--language", choices=PACKAGE_LANGUAGES, required=True)
    verify_parser.add_argument("--package", required=True)
    verify_parser.add_argument("--version", required=True)
    verify_parser.add_argument("--asset", type=Path, action="append", required=True)
    registry_parser = subparsers.add_parser("verify-pypi-artifacts")
    registry_parser.add_argument("--package", required=True)
    registry_parser.add_argument("--version", required=True)
    registry_parser.add_argument("--asset", type=Path, action="append", required=True)
    registry_parser.add_argument("--require-all", action="store_true")
    registry_parser.add_argument("--wait-seconds", type=int, default=0)
    arguments = parser.parse_args()
    try:
        if arguments.command == "plan":
            if arguments.ref:
                validate_release_ref(arguments.ref)
            plan = create_plan(
                arguments.component_path,
                arguments.tag_prefix,
                bump=arguments.bump or "",
                target_version=arguments.version or "",
            )
            arguments.json_output.write_text(json.dumps(asdict(plan), indent=2) + "\n", encoding="utf-8")
            write_github_output(arguments.github_output, plan)
        elif arguments.command == "release-title":
            print(connector_release_title(arguments.display_name, arguments.language, arguments.version))
        elif arguments.command == "notes":
            raw = json.loads(arguments.plan.read_text(encoding="utf-8"))
            raw["commits"] = tuple(raw["commits"])
            plan = ReleasePlan(**raw)
            notes, has_breaking_changes = release_notes(plan, arguments.repository)
            validate_breaking_bump(plan, has_breaking_changes)
            arguments.output.write_text(notes, encoding="utf-8")
        elif arguments.command == "language-manifest":
            write_language_release_manifest(arguments.output, arguments.language, arguments.package,
                                            arguments.version, arguments.tag, arguments.source_sha, arguments.asset)
        elif arguments.command == "verify-language-artifacts":
            verify_language_artifacts(arguments.language, arguments.package, arguments.version, arguments.asset)
        elif arguments.command == "verify-pypi-artifacts":
            verify_pypi_artifacts(arguments.package, arguments.version, arguments.asset, arguments.require_all,
                                  arguments.wait_seconds)
        elif arguments.command == "validate-language-package":
            validate = (validate_language_package_build_mode if arguments.print_sdk_build_mode
                        else validate_language_package)
            print(validate(arguments.component_path, arguments.language, DependencyReleaseLookup(arguments.main_ref),
                           not arguments.dry_run, arguments.allow_pending_go_release,
                           arguments.allow_pending_sdk_release))
        elif arguments.command == "rust-sdk-build-mode":
            print(language_sdk_build_mode(arguments.component_path, "rust", False))
        elif arguments.command == "cargo-sdk-patch-config":
            print(f"patch.crates-io.{RUST_SDK_CRATE}.path=" + toml_basic_string(str(arguments.sdk_directory.resolve())))
        elif arguments.command == "stamp-language-candidate-manifest":
            stamp_language_candidate_connector_manifest(arguments.component_path, arguments.language,
                                                        arguments.version)
        elif arguments.command == "stamp-package-candidate-version":
            stamp_package_candidate_version(arguments.component_path, arguments.language, arguments.version)
        else:
            tags = validate_connector(
                arguments.component_path,
                arguments.sdk_module,
                DependencyReleaseLookup(arguments.main_ref),
            )
            print(f"{arguments.component_path}: {', '.join(tags)}")
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError, json.JSONDecodeError, tarfile.TarError, zipfile.BadZipFile, KeyError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
