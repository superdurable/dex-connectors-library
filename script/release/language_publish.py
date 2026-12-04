# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

"""Select language releases and publish registry packages."""

from __future__ import annotations

import argparse
import base64
import hashlib
import http.client
import json
import os
import posixpath
import re
import secrets
import struct
import subprocess
import sys
import tarfile
import tempfile
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

if __package__:
    from .github_release_inventory import github_json, next_page_url, release_assets, release_inventory
else:
    from github_release_inventory import github_json, next_page_url, release_assets, release_inventory

PYPI_FIRST_PUBLISH_LIMIT = 3
GITHUB_FIRST_RELEASE_LIMIT = 15
GO_RELEASE_LIMIT = 15
# Their SDKs release outside this workflow, so their packages wait until the required SDK tag exists.
SDK_RELEASE_DEFERRAL_LANGUAGES = ("java", "rust")
SDK_RELEASE_PENDING = "sdk_release_pending"
SDK_RELEASE_INCOMPLETE = "sdk_release_incomplete"
SDK_REGISTRY_PENDING = "sdk_registry_pending"
SDK_RELEASE_LOOKUP_FAILURE = "sdk_release_lookup_failure"
RUST_REGISTRY_LOCK_PENDING = "rust_registry_lock_pending"
SDK_REQUIREMENT_INVALID = "sdk_requirement_invalid"
SDK_RELEASE_NOT_ON_MAIN = "sdk_release_not_on_main"
RUST_TAGGED_PATH_LOCK = "rust_tagged_path_lock"
# A rejected package is reported as failed and never built, so it cannot stop other packages' publication.
SDK_RELEASE_REJECT_REASONS = frozenset({SDK_REQUIREMENT_INVALID, SDK_RELEASE_NOT_ON_MAIN, RUST_TAGGED_PATH_LOCK})
# Tagged versions are repairs that are never deferred, so they come first.
GO_RELEASE_STATE_ORDER = {"tagged": 0, "update": 1, "first_release": 2}
CONNECTOR_RELEASE_COMPLETE = "connector-release.complete"
PYPI_RETRY_DELAYS = (20, 60, 120)
LOOKUP_RETRY_DELAYS = (1, 3, 7)
MAXIMUM_GITHUB_MATRIX_JOBS = 256
LANGUAGE_RELEASE_MANIFEST = "language-release.json"
PENDING_PYPI_NOTES_START = "<!-- pypi-upload-pending:start -->"
PENDING_PYPI_NOTES_END = "<!-- pypi-upload-pending:end -->"
STABLE_VERSION_PATTERN = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
PYTHON_TAG_SEPARATOR = "/python/"
SOURCE_SHA_PATTERN = re.compile(r"[0-9a-f]{40}")
LANGUAGE_RELEASE_COMPLETE = "language-release.complete"
CONNECTOR_RELEASE_METADATA = "connector-release.json"
CONNECTOR_UI_ARTIFACT = "connector-ui.tgz"
# A complete language release that lacks either file gets both from the repair job.
CONNECTOR_RELEASE_METADATA_ASSETS = (CONNECTOR_RELEASE_METADATA, CONNECTOR_RELEASE_METADATA + ".sha256")
CONNECTOR_RELEASE_REPAIR_LIMIT = 20
# Each check runs git show and connectorctl once, about 0.1 s.
CONNECTOR_RELEASE_CHECK_LIMIT = 100
# connectorctl release-artifact exits with this code only when the manifest rules reject the release source.
RELEASE_SOURCE_REJECTED_EXIT_CODE = 3
# It exits with this code when the manifest declares Studio UI and no UI artifact was passed.
UI_ARTIFACT_REQUIRED_EXIT_CODE = 4
# It exits with this code when a declared language's package metadata is absent.
LANGUAGE_PACKAGE_FILE_MISSING_EXIT_CODE = 5
CONNECTOR_LANGUAGE_TAG_PATTERN = re.compile(
    r"(?P<directory>.+)/(?P<language>python|typescript|java|rust)/"
    r"(?P<version>v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*))")
LANGUAGE_PACKAGE_FILES = {"python": "python/pyproject.toml", "typescript": "typescript/package.json",
                          "java": "java/gradle.properties", "rust": "rust/Cargo.toml"}


def has_registry_project(language: str, package: str) -> bool:
    if language == "python":
        url = f"https://pypi.org/pypi/{urllib.parse.quote(package)}/json"
    elif language == "typescript":
        url = f"https://registry.npmjs.org/{urllib.parse.quote(package, safe='')}"
    elif language == "java":
        group_id, separator, artifact_id = package.partition(":")
        if separator != ":" or not group_id or not artifact_id:
            raise ValueError(f"Java package must be a groupId:artifactId coordinate, not {package}")
        url = (f"https://repo1.maven.org/maven2/{urllib.parse.quote(group_id.replace('.', '/'))}/"
               f"{urllib.parse.quote(artifact_id, safe='')}/maven-metadata.xml")
    elif language == "rust":
        url = f"https://crates.io/api/v1/crates/{urllib.parse.quote(package, safe='')}"
    else:
        raise ValueError(f"unsupported language: {language}")
    return has_registry_url(url, f"{language} project {package}")


def has_registry_version(language: str, package: str, version: str) -> bool:
    """Report whether Maven Central or crates.io already serves one Java or Rust package version.

    Neither registry accepts a version twice, so a rerun after a successful upload skips the upload.
    """
    plain_version = version.removeprefix("v")
    if language == "java":
        group_id, separator, artifact_id = package.partition(":")
        if separator != ":" or not group_id or not artifact_id:
            raise ValueError(f"Java package must be a groupId:artifactId coordinate, not {package}")
        url = (f"https://repo1.maven.org/maven2/{urllib.parse.quote(group_id.replace('.', '/'))}/"
               f"{urllib.parse.quote(artifact_id, safe='')}/{urllib.parse.quote(plain_version, safe='')}/"
               f"{urllib.parse.quote(artifact_id, safe='')}-{urllib.parse.quote(plain_version, safe='')}.pom")
    elif language == "rust":
        url = (f"https://crates.io/api/v1/crates/{urllib.parse.quote(package, safe='')}/"
               f"{urllib.parse.quote(plain_version, safe='')}")
    else:
        raise ValueError(f"registry version lookup supports Java and Rust, not {language}")
    return has_registry_url(url, f"{language} package {package} {plain_version}")


def publish_registry_package(language: str, package: str, version: str, dist: Path,
                             maven_metadata: Path | None, component_path: Path | None,
                             wait_for_registry: bool) -> None:
    """Publish the verified archives without building them again."""
    if __package__:
        from .component_release import expected_language_artifact_names, verify_language_artifacts
    else:
        from component_release import expected_language_artifact_names, verify_language_artifacts

    assets = [dist / name for name in expected_language_artifact_names(language, package, version)]
    verify_language_artifacts(language, package, version, assets)
    plain_version = version.removeprefix("v")
    if language == "java":
        if maven_metadata is None or component_path is None:
            raise ValueError("Java publication requires a package directory, POM, and Javadoc JAR")
        assets = [*assets, *verify_maven_publication(package, plain_version, maven_metadata, component_path)]
    if has_registry_version(language, package, version):
        print(f"::notice::{package} {version} is already published; skipping the upload.")
        return
    if language == "java":
        publish_maven_package(package, plain_version, assets)
    else:
        publish_crate_package(assets[0], package, plain_version)
    if not wait_for_registry:
        return
    deadline = time.monotonic() + 300
    while not has_registry_version(language, package, version):
        if time.monotonic() >= deadline:
            raise RuntimeError(f"{package} {version} did not become available in the registry")
        time.sleep(5)


def verify_maven_publication(package: str, version: str, metadata: Path, component_path: Path) -> list[Path]:
    if __package__:
        from .component_release import JAVA_GROUP_ID, JAVA_SDK_ARTIFACT_ID, java_package_properties
    else:
        from component_release import JAVA_GROUP_ID, JAVA_SDK_ARTIFACT_ID, java_package_properties

    group, artifact = package.split(":")
    pom = metadata / f"{artifact}-{version}.pom"
    javadoc = metadata / f"{artifact}-{version}-javadoc.jar"
    if any(path.is_symlink() or not path.is_file() for path in (pom, javadoc)):
        raise ValueError("Maven publication requires a regular POM and Javadoc JAR")
    if not zipfile.is_zipfile(javadoc):
        raise ValueError("Maven Javadoc archive is invalid")
    namespace = {"": "http://maven.apache.org/POM/4.0.0"}
    try:
        project = ET.parse(pom).getroot()
    except ET.ParseError as error:
        raise ValueError("Maven POM XML is invalid") from error
    identity = tuple(project.findtext(key, namespaces=namespace) for key in ("groupId", "artifactId", "version"))
    if project.tag != f"{{{namespace['']}}}project" or identity != (group, artifact, version):
        raise ValueError("Maven POM identity does not match the release")

    sdk_version = java_package_properties(component_path).get("dexConnectorsSdkVersion", "")
    sdk_coordinates = (JAVA_GROUP_ID, JAVA_SDK_ARTIFACT_ID)
    dependencies = set()
    for dependency in project.findall("dependencies/dependency", namespace):
        coordinates = tuple(dependency.findtext(key, "", namespace) for key in ("groupId", "artifactId"))
        requirement = dependency.findtext("version", "", namespace)
        scope = dependency.findtext("scope", "compile", namespace)
        if (not all(re.fullmatch(r"[a-zA-Z0-9_.-]+", coordinate) for coordinate in coordinates)
                or not requirement.strip() or "${" in requirement or scope == "system"
                or dependency.find("systemPath", namespace) is not None):
            raise ValueError(f"Maven POM dependency {':'.join(coordinates)} must use published coordinates and a version")
        if coordinates == sdk_coordinates:
            if (coordinates in dependencies or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", sdk_version)
                    or requirement != sdk_version or scope not in {"compile", "runtime"}):
                raise ValueError("Maven POM Connector SDK dependency must match dexConnectorsSdkVersion")
        dependencies.add(coordinates)
    if sdk_coordinates not in dependencies:
        raise ValueError("Maven POM is missing the Connector SDK dependency")

    repository = "github.com/superdurable/dex-connectors-library"
    scm_url = project.findtext("scm/url", "", namespace).rstrip("/").removesuffix(".git")
    connections = {f"scm:git:https://{repository}", f"scm:git:ssh://git@{repository}",
                   f"scm:git:git@{repository.replace('/', ':', 1)}"}
    if scm_url != f"https://{repository}" or any(
            project.findtext(f"scm/{field}", "", namespace).removesuffix(".git") not in connections
            for field in ("connection", "developerConnection")):
        raise ValueError("Maven POM SCM must identify the Dex Connectors Library repository")
    return [pom, javadoc]


def publish_maven_package(package: str, version: str, assets: list[Path]) -> None:
    group, artifact = package.split(":")
    with tempfile.TemporaryDirectory() as temporary_directory:
        bundle = maven_publication_bundle(Path(temporary_directory), group, artifact, version, assets)
    username = require_registry_secret("MAVEN_CENTRAL_USERNAME")
    password = require_registry_secret("MAVEN_CENTRAL_PASSWORD")
    token = base64.b64encode(f"{username}:{password}".encode()).decode()
    boundary = secrets.token_hex(16)
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"bundle\"; filename=\"publication.zip\"\r\n"
            "Content-Type: application/octet-stream\r\n\r\n").encode() + bundle + f"\r\n--{boundary}--\r\n".encode()
    deployment_id = registry_publish_request(
        "central.sonatype.com", "POST", "/api/v1/publisher/upload?publishingType=AUTOMATIC",
        f"Bearer {token}", f"multipart/form-data; boundary={boundary}", body).decode().strip()
    if not re.fullmatch(r"[0-9a-f-]{36}", deployment_id):
        raise RuntimeError("Maven Central returned an invalid deployment ID")
    print(f"Maven Central deployment: {deployment_id}")


def maven_publication_bundle(directory: Path, group: str, artifact: str, version: str, assets: list[Path]) -> bytes:
    signing_key = require_registry_secret("GPG_SECRET_KEY")
    gpg = ["gpg", "--batch", "--homedir", str(directory)]
    subprocess.run([*gpg, "--import"], input=signing_key.encode(), check=True)
    repository_path = f"{group.replace('.', '/')}/{artifact}/{version}"
    bundle = directory / "publication.zip"
    with zipfile.ZipFile(bundle, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for asset in assets:
            data = asset.read_bytes()
            signature = subprocess.run([*gpg, "--armor", "--detach-sign", "--output", "-"],
                                       input=data, stdout=subprocess.PIPE, check=True).stdout
            entry = f"{repository_path}/{asset.name}"
            archive.writestr(entry, data)
            archive.writestr(entry + ".asc", signature)
            for algorithm in ("md5", "sha1"):
                archive.writestr(f"{entry}.{algorithm}", hashlib.new(algorithm, data, usedforsecurity=False).hexdigest())
    return bundle.read_bytes()


def publish_crate_package(asset: Path, package: str, version: str) -> None:
    metadata = json.dumps(crate_publish_metadata(asset, package, version)).encode()
    crate = asset.read_bytes()
    body = struct.pack("<I", len(metadata)) + metadata + struct.pack("<I", len(crate)) + crate
    response = registry_publish_request("crates.io", "PUT", "/api/v1/crates/new",
                                        require_registry_secret("CRATES_IO_TOKEN"), "application/octet-stream", body)
    if json.loads(response).get("errors"):
        raise RuntimeError("crates.io rejected the package metadata")


def crate_publish_metadata(asset: Path, package: str, version: str) -> dict[str, object]:
    archive_root = f"{package}-{version}"
    with tarfile.open(asset, "r:gz") as archive:
        cargo_toml = archive.extractfile(f"{archive_root}/Cargo.toml")
        if cargo_toml is None:
            raise ValueError("crate does not contain Cargo.toml")
        manifest = tomllib.loads(cargo_toml.read().decode())
        package_metadata = manifest["package"]
        readme_file = package_metadata.get("readme")
        readme = None
        if isinstance(readme_file, str):
            readme_member = archive.extractfile(f"{archive_root}/{readme_file}")
            if readme_member is None:
                raise ValueError("crate does not contain its declared README")
            readme = readme_member.read().decode()
    metadata = {key: package_metadata.get(key.replace("_", "-"))
                for key in ("description", "documentation", "homepage", "license", "license_file",
                            "repository", "links", "rust_version")}
    metadata.update({key: package_metadata.get(key, []) for key in ("authors", "keywords", "categories")})
    dependencies = cargo_publish_dependencies(manifest, None)
    for target, target_manifest in manifest.get("target", {}).items():
        dependencies.extend(cargo_publish_dependencies(target_manifest, target))
    features = manifest.get("features", {})
    for feature, members in features.items():
        if any(member.startswith("dep:") for member in members):
            raise ValueError(f"crate feature {feature} uses unsupported dep: syntax in registry publication")
    metadata.update(name=package, vers=version, deps=dependencies, features=features,
                    badges=manifest.get("badges", {}), readme=readme,
                    readme_file=readme_file if isinstance(readme_file, str) else None)
    return metadata


def cargo_publish_dependencies(manifest: dict, target: str | None) -> list[dict[str, object]]:
    dependencies = []
    for kind, table in (("normal", "dependencies"), ("dev", "dev-dependencies"), ("build", "build-dependencies")):
        for alias, requirement in manifest.get(table, {}).items():
            if isinstance(requirement, str):
                requirement = {"version": requirement}
            version = requirement.get("version")
            if not isinstance(version, str) or not version.strip():
                raise ValueError(f"crate dependency {alias} must declare a version")
            if any(key in requirement for key in ("path", "git", "registry", "registry-index")):
                raise ValueError(f"crate dependency {alias} must use crates.io")
            dependencies.append({
                "name": requirement.get("package", alias), "version_req": version,
                "features": requirement.get("features", []), "optional": requirement.get("optional", False),
                "default_features": requirement.get("default-features", True), "target": target, "kind": kind,
                "registry": None, "explicit_name_in_toml": alias if "package" in requirement else None,
            })
    return dependencies


def require_registry_secret(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise ValueError(f"{name} is missing")
    return value


def registry_publish_request(host: str, method: str, path: str, authorization: str, content_type: str,
                             body: bytes) -> bytes:
    connection = http.client.HTTPSConnection(host, timeout=60)
    try:
        connection.request(method, path, body, headers={"Authorization": authorization, "Content-Type": content_type,
                                                        "User-Agent": "dex-connector-release/1", "Accept": "application/json"})
        response = connection.getresponse()
        if not 200 <= response.status < 300:
            raise RuntimeError(f"{host} rejected the upload: HTTP {response.status}")
        return response.read()
    finally:
        connection.close()


def has_registry_url(url: str, description: str, *, sleep=time.sleep) -> bool:
    return request_registry(url, description, lambda _response: True, sleep=sleep) is not None


def read_registry_json(url: str, description: str, *, sleep=time.sleep) -> object | None:
    """Return the registry's JSON document, or None when the registry reports 404."""
    return request_registry(url, description, json.load, sleep=sleep)


def request_registry(url: str, description: str, read_response, *, sleep=time.sleep):
    request = urllib.request.Request(url, headers={"User-Agent": "dex-connector-release/1"})
    for attempt in range(len(LOOKUP_RETRY_DELAYS) + 1):
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                return read_response(response)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            if error.code != 429 and error.code < 500:
                raise RuntimeError(f"registry lookup failed for {description}: HTTP {error.code}") from error
            reason = f"HTTP {error.code}"
        except (urllib.error.URLError, TimeoutError) as error:
            reason = str(error)
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise RuntimeError(f"registry lookup failed for {description}: invalid JSON") from error
        if attempt == len(LOOKUP_RETRY_DELAYS):
            raise RuntimeError(f"registry lookup failed for {description} after retries: {reason}")
        sleep(LOOKUP_RETRY_DELAYS[attempt])
    raise AssertionError("unreachable")


def pypi_public_version(version: str) -> str:
    return version.removeprefix("v").replace("-rc.", "rc")


def has_wheel_and_sdist(files: object) -> bool:
    if not isinstance(files, list):
        return False
    package_types = {entry.get("packagetype") for entry in files if isinstance(entry, dict)}
    return {"bdist_wheel", "sdist"} <= package_types


def has_pypi_release_files(package: str, version: str, *, read=read_registry_json) -> bool:
    """Report whether PyPI serves both the wheel and the sdist of one release."""
    url = (f"https://pypi.org/pypi/{urllib.parse.quote(package, safe='')}/"
           f"{urllib.parse.quote(pypi_public_version(version), safe='')}/json")
    release = read(url, f"PyPI release {package} {version}")
    if release is None:
        return False
    if not isinstance(release, dict):
        raise RuntimeError(f"PyPI release lookup returned invalid data for {package} {version}")
    return has_wheel_and_sdist(release.get("urls"))


def read_release_inventory() -> dict[str, list[str]]:
    inventory_path = os.environ.get("GH_RELEASE_INVENTORY_PATH")
    inventory = (json.loads(Path(inventory_path).read_text(encoding="utf-8"))
                 if inventory_path else release_inventory())
    if inventory.get("_inventory_unavailable"):
        raise RuntimeError("GitHub release inventory is unavailable")
    return inventory


def list_completed_language_tags() -> set[str]:
    return {tag for tag, assets in read_release_inventory().items() if "language-release.complete" in assets}


def list_completed_go_tags() -> set[str]:
    return {tag for tag, assets in read_release_inventory().items() if CONNECTOR_RELEASE_COMPLETE in assets}


def has_run_project_limit_artifact(repository: str, run_id: str, *, fetch=github_json) -> bool:
    artifact_name = f"pypi-project-limit-{run_id}"
    url = f"https://api.github.com/repos/{repository}/actions/runs/{run_id}/artifacts?per_page=100"
    while url:
        response, links = fetch(url)
        if not isinstance(response, dict):
            raise RuntimeError("PyPI project-limit artifact lookup returned invalid data")
        if any(artifact.get("name") == artifact_name for artifact in response.get("artifacts", [])):
            return True
        url = next_page_url(links)
    return False


def is_release_complete(item: dict[str, str], completed_tags: set[str]) -> bool:
    return item["tag_prefix"] + item["version"] in completed_tags


def select_go_releases(items: list[dict[str, str]], go_release_limit: int,
                       completed_go_tags: set[str] | None) -> dict[str, list[dict[str, str]]]:
    """Start at most ``go_release_limit`` Go releases that need work and defer the remaining pending versions.

    Each item's ``release_state`` from ``connectorctl release-matrix`` ranks tagged versions, then updates of
    released connectors, then first releases, each in catalog order, and is removed from the returned items.
    A tagged version is always selected, because a later run selects it only while its release is incomplete;
    it takes a slot unless ``completed_go_tags`` shows its release complete. ``None`` means the inventory is
    unavailable, so every tagged version takes a slot. Pending versions also wait once the matrix holds the
    GitHub job limit. A deferred version has no tag yet, so a later run selects it again. More tagged versions
    than the job limit raise ``ValueError``.
    """
    if not 1 <= go_release_limit <= MAXIMUM_GITHUB_MATRIX_JOBS:
        raise ValueError(f"Go release limit must be between 1 and {MAXIMUM_GITHUB_MATRIX_JOBS}")
    ranked: list[tuple[int, int, dict[str, str]]] = []
    for index, item in enumerate(items):
        state = item.get("release_state")
        if state not in GO_RELEASE_STATE_ORDER:
            raise ValueError(f"Go release matrix item has an unknown release_state: {state!r}")
        ranked.append((GO_RELEASE_STATE_ORDER[state], index, item))
    selected: list[dict[str, str]] = []
    deferred: list[dict[str, str]] = []
    used_slots = 0
    for _, _, item in sorted(ranked, key=lambda entry: entry[:2]):
        state = item.pop("release_state")
        if state == "tagged":
            selected.append(item)
            if completed_go_tags is None or item["tag_prefix"] + item["version"] not in completed_go_tags:
                used_slots += 1
        elif used_slots < go_release_limit and len(selected) < MAXIMUM_GITHUB_MATRIX_JOBS:
            selected.append(item)
            used_slots += 1
        else:
            item["defer_reason"] = "go_release_cap"
            deferred.append(item)
    if len(selected) > MAXIMUM_GITHUB_MATRIX_JOBS:
        raise ValueError(f"Go release matrix needs {len(selected)} tagged versions; at most "
                         f"{MAXIMUM_GITHUB_MATRIX_JOBS} fit in one run")
    return {"selected": selected, "deferred": deferred}


def import_component_release():
    """Import component_release lazily; publish jobs copy this script without it."""
    if __package__:
        from . import component_release
    else:
        import component_release
    return component_release


class SDKReleaseHoldFinder:
    """Finds why a Java or Rust package cannot release now, checking each SDK tag's release state once per run.

    Calling it with a language matrix item returns (reason, detail), or None when the package can release. A
    reason in SDK_RELEASE_REJECT_REASONS rejects the package; any other defers it. The package is read from the
    source its build uses: the language tag when it exists, as in a repair, else the planned checkout.
    """

    def __init__(self, lookup=None) -> None:
        self.component_release = import_component_release()
        self.lookup = lookup or self.component_release.DependencyReleaseLookup("origin/main")
        self.sdk_release_states: dict[str, tuple[str, str] | None] = {}

    def __call__(self, item: dict[str, str]) -> tuple[str, str] | None:
        component_release = self.component_release
        language = item["language"]
        package_path = f"{item['directory']}/{language}"
        language_tag = item["tag_prefix"] + item["version"]
        try:
            is_tagged = self.lookup.has_tag(language_tag)
        except component_release.GitTagLookupError as error:
            return SDK_RELEASE_LOOKUP_FAILURE, str(error)
        read_source_file = (component_release.git_revision_file_reader(f"refs/tags/{language_tag}")
                            if is_tagged else component_release.read_working_tree_file)
        try:
            sdk_tag = component_release.java_or_rust_sdk_release_tag(package_path, language, read_source_file)
            lock_path = f"{package_path}/Cargo.lock"
            lock_uses_path_sdk = language == "rust" and component_release.rust_lock_uses_path_sdk(
                read_source_file(lock_path), lock_path)
        except (OSError, ValueError, tomllib.TOMLDecodeError) as error:
            return SDK_REQUIREMENT_INVALID, f"its SDK requirement cannot be read: {error}"
        # No SDK release can fix a tag's lockfile, so this rejection precedes every SDK wait.
        if lock_uses_path_sdk and is_tagged:
            return (RUST_TAGGED_PATH_LOCK,
                    f"{lock_path} at {language_tag} locks the SDK as a path source, so this tag can never publish; "
                    "commit a Cargo.lock that locks the crates.io SDK and release a new connector version")
        sdk_release_state = self.read_sdk_release_state(sdk_tag, language)
        if sdk_release_state is not None:
            return sdk_release_state
        if lock_uses_path_sdk:
            return (RUST_REGISTRY_LOCK_PENDING,
                    f"{lock_path} still locks the SDK as a path source; regenerate it against {sdk_tag}")
        return None

    def read_sdk_release_state(self, sdk_tag: str, language: str) -> tuple[str, str] | None:
        """Return the cached hold that an SDK tag's release state imposes, or None when the SDK is ready."""
        if sdk_tag not in self.sdk_release_states:
            self.sdk_release_states[sdk_tag] = self.look_up_sdk_release_state(sdk_tag, language)
        return self.sdk_release_states[sdk_tag]

    def look_up_sdk_release_state(self, sdk_tag: str, language: str) -> tuple[str, str] | None:
        component_release = self.component_release
        try:
            if not self.lookup.has_tag(sdk_tag):
                if component_release.sdk_tag_names_in_repository_version(sdk_tag, language):
                    return SDK_RELEASE_PENDING, f"its required SDK release {sdk_tag} does not exist yet"
                return (SDK_REQUIREMENT_INVALID,
                        f"it requires {sdk_tag}, which is neither released nor the in-repository SDK")
        except component_release.GitTagLookupError as error:
            return SDK_RELEASE_LOOKUP_FAILURE, str(error)
        except (OSError, ValueError, tomllib.TOMLDecodeError) as error:
            return SDK_REQUIREMENT_INVALID, f"the in-repository {language} SDK version cannot be read: {error}"
        try:
            if not self.lookup.is_tag_reachable_from_main(sdk_tag):
                return SDK_RELEASE_NOT_ON_MAIN, f"its required SDK release {sdk_tag} is not reachable from main"
            if LANGUAGE_RELEASE_MANIFEST not in self.lookup.release_asset_names(sdk_tag, allow_missing=True):
                return SDK_RELEASE_INCOMPLETE, f"the {sdk_tag} GitHub release has no {LANGUAGE_RELEASE_MANIFEST} yet"
            if not self.lookup.is_language_sdk_published(language, sdk_tag.rsplit("/v", 1)[1]):
                return SDK_REGISTRY_PENDING, f"the registry does not serve {sdk_tag} yet"
        except (OSError, ValueError, RuntimeError) as error:
            return SDK_RELEASE_LOOKUP_FAILURE, f"cannot check {sdk_tag}: {error}"
        return None


def select_release_matrices(items: list[dict[str, str]], first_publish_limit: int,
                            *, github_release_limit: int = GITHUB_FIRST_RELEASE_LIMIT,
                            completed_tags: set[str] | None = None,
                            deferred_go_directories: frozenset[str] = frozenset(),
                            release_created_at: dict[str, str] | None = None,
                            release_package=None,
                            project_exists=has_registry_project,
                            pypi_release_exists=has_pypi_release_files,
                            pending_upload_directory: str | None = None,
                            include_pending_pypi: bool = True,
                            sdk_release_hold=None) -> dict[str, object]:
    """Queue Python first releases for GitHub first and completed releases missing from PyPI for upload.

    ``pending_upload_directory`` limits pending uploads to that exact connector directory.
    A package of a connector in ``deferred_go_directories`` waits with its Go release, whose tag it requires.
    A Java or Rust package held by ``sdk_release_hold`` waits as deferred, or is rejected when its SDK
    requirement is invalid; rejected packages are never built.
    """
    # Zero pauses new PyPI projects; uploads to existing projects continue.
    if first_publish_limit < 0:
        raise ValueError("PyPI first publish limit must not be negative")
    if github_release_limit < 1:
        raise ValueError("GitHub first release limit must be positive")
    if pending_upload_directory is not None and not is_connector_directory(pending_upload_directory):
        raise ValueError(f"pending upload directory is not a connector directory: {pending_upload_directory}")
    completed = completed_tags or set()
    updates: list[dict[str, str]] = []
    first: list[dict[str, str]] = []
    github_first: list[dict[str, str]] = []
    deferred: list[dict[str, str]] = []
    rejected: list[dict[str, str]] = []
    pypi_pending = select_pending_pypi_uploads(
        completed, first_publish_limit, deferred, release_created_at=release_created_at or {},
        release_package=release_package or read_release_package, project_exists=project_exists,
        pypi_release_exists=pypi_release_exists, pending_upload_directory=pending_upload_directory) if include_pending_pypi else []
    github_first_count = 0
    for item in items:
        if is_release_complete(item, completed):
            continue
        if item["directory"] in deferred_go_directories:
            item["defer_reason"] = "go_release_deferred"
            deferred.append(item)
            continue
        if item["language"] in SDK_RELEASE_DEFERRAL_LANGUAGES:
            if sdk_release_hold is None:
                sdk_release_hold = SDKReleaseHoldFinder()
            hold = sdk_release_hold(item)
        else:
            hold = None
        if hold:
            reason, detail = hold
            if reason in SDK_RELEASE_REJECT_REASONS:
                print(f"::error::Not releasing {item['tag_prefix']}{item['version']} ({reason}): {detail}",
                      file=sys.stderr)
                item["reject_reason"] = reason
                rejected.append(item)
            elif reason == SDK_RELEASE_LOOKUP_FAILURE:
                print(f"::warning::Deferring {item['tag_prefix']}{item['version']} after an infrastructure lookup "
                      f"failure: {detail}", file=sys.stderr)
                item["defer_reason"] = reason
                deferred.append(item)
            else:
                print(f"::notice::Deferring {item['tag_prefix']}{item['version']} ({reason}): {detail}.")
                item["defer_reason"] = reason
                deferred.append(item)
            continue
        try:
            has_project = project_exists(item["language"], item["package"])
        except RuntimeError as error:
            print(f"::warning::{error}; deferring {item['package']} without blocking Go releases", file=sys.stderr)
            item["defer_reason"] = "registry_lookup_failure"
            deferred.append(item)
            continue
        if has_project:
            updates.append(item)
        elif item["language"] != "python":
            item["first_publish"] = True
            first.append(item)
        elif github_first_count >= github_release_limit:
            item["defer_reason"] = "github_release_cap"
            deferred.append(item)
        else:
            item["first_publish"] = True
            item["pypi_deferred_reason"] = "github_first_release"
            github_first.append(item)
            github_first_count += 1
    defer_beyond_matrix_limit([updates, first, github_first], deferred)
    defer_beyond_matrix_limit([pypi_pending], deferred)
    for index, item in enumerate(updates + first + github_first):
        item["artifact_index"] = index
    return {"updates": updates, "first": first, "github_first": github_first, "pypi_pending": pypi_pending,
            "deferred": deferred, "rejected": rejected,
            "pending_count": len(updates) + len(first) + len(github_first) + len(pypi_pending) + len(deferred)
            + len(rejected)}


def select_pending_pypi_uploads(completed_tags: set[str], first_publish_limit: int, deferred: list[dict[str, str]],
                                *, release_created_at: dict[str, str], release_package, project_exists,
                                pypi_release_exists, pending_upload_directory: str | None) -> list[dict[str, str]]:
    """Queue completed Python releases missing from PyPI, oldest GitHub release first, optionally for one directory."""
    python_releases = {tag: release for tag in completed_tags
                       if (release := split_python_connector_tag(tag)) is not None
                       and pending_upload_directory in (None, release[0])}
    # A tag without a recorded creation time sorts after every dated tag.
    python_tags = sorted(python_releases, key=lambda tag: (release_created_at.get(tag) or "￿", tag))
    pending: list[dict[str, str]] = []
    allocated_new_projects: set[str] = set()
    capped_new_projects: set[str] = set()
    for tag in python_tags:
        directory, version = python_releases[tag]
        item: dict[str, object] = {"directory": directory, "tag_prefix": f"{directory}/python/", "version": version,
                                   "language": "python", "github_released": True}
        try:
            item["package"] = release_package(directory, tag)
            if pypi_release_exists(item["package"], version):
                continue
            has_project = project_exists("python", item["package"])
        except (RuntimeError, ValueError) as error:
            print(f"::warning::{error}; checking the PyPI upload of {tag} again next run", file=sys.stderr)
            item["defer_reason"] = "registry_lookup_failure"
            deferred.append(item)
            continue
        package = item["package"]
        if has_project:
            pending.append(item)
        elif package in allocated_new_projects:
            # A later version of a project already queued in this run needs no extra project slot.
            item["first_publish"] = True
            pending.append(item)
        elif package in capped_new_projects or len(allocated_new_projects) >= first_publish_limit:
            capped_new_projects.add(package)
            item["defer_reason"] = "first_publish_cap"
            deferred.append(item)
        else:
            allocated_new_projects.add(package)
            item["first_publish"] = True
            pending.append(item)
    return pending


def split_python_connector_tag(tag: str) -> tuple[str, str] | None:
    """Return the connector directory and stable version of a Python connector release tag, or None."""
    directory, separator, version = tag.rpartition(PYTHON_TAG_SEPARATOR)
    if not separator or not STABLE_VERSION_PATTERN.fullmatch(version) or not is_connector_directory(directory):
        return None
    return directory, version


def is_connector_directory(directory: str) -> bool:
    """Apply the rules of connectorctl validateConnectorDirectory."""
    if (not directory or directory.startswith("/") or posixpath.normpath(directory) != directory
            or "\\" in directory):
        return False
    if not directory.startswith("connectors/") or not directory.removeprefix("connectors/"):
        return False
    return all(segment not in ("", ".", "..") for segment in directory.split("/"))


def read_release_package(directory: str, tag: str) -> str:
    """Read the Python distribution name from the release tag's own pyproject.toml."""
    reachable = subprocess.run(("git", "merge-base", "--is-ancestor", tag, "HEAD"), capture_output=True, check=False)
    if reachable.returncode != 0:
        raise RuntimeError(f"release tag is not reachable from HEAD: {tag}")
    pyproject = subprocess.run(("git", "show", f"{tag}:{directory}/python/pyproject.toml"),
                               capture_output=True, text=True, check=False)
    if pyproject.returncode != 0:
        raise RuntimeError(f"cannot read {directory}/python/pyproject.toml at {tag}")
    name = tomllib.loads(pyproject.stdout).get("project", {}).get("name")
    if not isinstance(name, str) or not name:
        raise ValueError(f"{directory}/python/pyproject.toml at {tag} has no project name")
    return name


def read_release_created_at() -> dict[str, str]:
    """Return GitHub release creation times by tag, or an empty map when the plan recorded none."""
    path = os.environ.get("GH_RELEASE_CREATED_AT_PATH")
    if not path or not Path(path).is_file():
        return {}
    created_at = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(created_at, dict) or any(not isinstance(value, str) for value in created_at.values()):
        raise ValueError("GitHub release creation times must map tags to timestamps")
    return created_at


def defer_beyond_matrix_limit(queues: list[list[dict[str, str]]], deferred: list[dict[str, str]]) -> None:
    """Keep earlier queues whole and defer later entries once one matrix reaches the GitHub job limit."""
    remaining = MAXIMUM_GITHUB_MATRIX_JOBS
    for queue in queues:
        for item in queue[remaining:]:
            item["defer_reason"] = "matrix_limit"
            deferred.append(item)
        del queue[remaining:]
        remaining -= len(queue)


def count_sdk_lookup_failures(selection: dict[str, object]) -> int:
    """Count packages deferred because an SDK tag, GitHub, or registry lookup failed after its retries."""
    return sum(1 for item in selection["deferred"] if item.get("defer_reason") == SDK_RELEASE_LOOKUP_FAILURE)


def write_selection_outputs(output_path: Path, selection: dict[str, object],
                            go_selection: dict[str, list[dict[str, str]]]) -> None:
    built = selection["updates"] + selection["first"] + selection["github_first"]
    with output_path.open("a", encoding="utf-8") as output:
        output.write(f"matrix={json.dumps({'include': go_selection['selected']}, separators=(',', ':'))}\n")
        output.write(f"count={len(go_selection['selected'])}\n")
        output.write(f"go_deferred_count={len(go_selection['deferred'])}\n")
        for name in ("updates", "first", "github_first", "pypi_pending", "deferred"):
            items = selection[name]
            output.write(f"{name}_matrix={json.dumps({'include': items}, separators=(',', ':'))}\n")
            output.write(f"{name}_count={len(items)}\n")
        output.write(f"language_count={len(built)}\n")
        output.write(f"language_matrix={json.dumps({'include': built}, separators=(',', ':'))}\n")
        output.write(f"pending_count={selection['pending_count']}\n")
        output.write(f"rejected_count={len(selection.get('rejected', []))}\n")
        output.write(f"sdk_lookup_failure_count={count_sdk_lookup_failures(selection)}\n")


def write_pending_pypi_selection_outputs(output_path: Path, pending: list[dict[str, str]],
                                         deferred: list[dict[str, str]]) -> None:
    """Write the standalone PyPI retry matrix and the reason for each deferred release."""
    with output_path.open("a", encoding="utf-8") as output:
        output.write(f"pypi_pending_matrix={json.dumps({'include': pending}, separators=(',', ':'))}\n")
        output.write(f"pypi_pending_count={len(pending)}\n")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as summary:
            summary.write("## Pending PyPI uploads\n\n")
            summary.write(f"- queued: {len(pending)} — {', '.join(item['tag_prefix'] + item['version'] for item in pending) or 'none'}\n")
            summary.write(f"- deferred: {len(deferred)} — {', '.join(item['tag_prefix'] + item['version'] + ' (' + item['defer_reason'] + ')' for item in deferred) or 'none'}\n")


def is_project_creation_limit(message: str) -> bool:
    return "429" in message and "too many new projects created" in message.lower()


def publish_pypi(assets: list[str], *, delays: tuple[int, ...] = PYPI_RETRY_DELAYS,
                 run=subprocess.run, sleep=time.sleep) -> str:
    command = ("uv", "publish", "--check-url", "https://pypi.org/simple/", *assets)
    for attempt in range(len(delays) + 1):
        result = run(command, capture_output=True, text=True, check=False)
        token = os.environ.get("UV_PUBLISH_TOKEN", "")
        message = (result.stdout + result.stderr).replace(token, "[redacted]") if token else result.stdout + result.stderr
        if result.returncode == 0:
            print(message)
            return "published"
        if not is_project_creation_limit(message):
            raise RuntimeError(f"PyPI upload failed: {message.strip()}")
        if attempt == len(delays):
            print("::notice::Deferred first PyPI publish: PyPI project-creation limit (429 Too many new projects created); the next scheduled run will retry.")
            return "deferred"
        print(f"::warning::PyPI project-creation limit; retrying after {delays[attempt]} seconds")
        sleep(delays[attempt])
    raise AssertionError("unreachable")


def pending_pypi_notes_block(repository: str, tag: str, package: str, version: str, directory: str,
                             wheel_name: str) -> str:
    """Describe GitHub install commands in words that stay true after the PyPI upload."""
    repository_url = f"https://github.com/{repository}"
    wheel_url = f"{repository_url}/releases/download/{urllib.parse.quote(tag, safe='')}/{urllib.parse.quote(wheel_name)}"
    public_version = pypi_public_version(version)
    return "\n".join([
        PENDING_PYPI_NOTES_START,
        "## Install",
        "",
        "This release reached GitHub before PyPI: PyPI limits how many new projects one account can",
        "create each day, so the release workflow uploads these exact archives to PyPI when the limit",
        f"allows. If `pip install {package}=={public_version}` cannot find this version yet, install the",
        "wheel attached to this release:",
        "",
        "```sh",
        f"pip install {wheel_url}",
        "```",
        "",
        "Or build the same version from its release tag:",
        "",
        "```sh",
        f'pip install "{package} @ git+{repository_url}@{tag}#subdirectory={directory}/python"',
        "```",
        PENDING_PYPI_NOTES_END,
        "",
    ])


def add_pending_pypi_notes(notes: str, block: str) -> str:
    """Append the pending PyPI block, replacing an earlier one so reruns stay idempotent."""
    return without_pending_pypi_notes(notes).rstrip("\n") + "\n\n" + block


def published_pypi_notes(notes: str, package: str, version: str) -> str:
    """Replace the pending PyPI block with the registry install command; leave other notes unchanged."""
    if PENDING_PYPI_NOTES_START not in notes:
        return notes
    install = "\n".join(["## Install", "", "```sh", f"pip install {package}=={pypi_public_version(version)}", "```", ""])
    return without_pending_pypi_notes(notes).rstrip("\n") + "\n\n" + install


def without_pending_pypi_notes(notes: str) -> str:
    start = notes.find(PENDING_PYPI_NOTES_START)
    if start < 0:
        return notes
    end = notes.find(PENDING_PYPI_NOTES_END, start)
    if end < 0:
        raise ValueError("release notes have an unterminated pending PyPI block")
    return notes[:start] + notes[end + len(PENDING_PYPI_NOTES_END):].lstrip("\n")


def verify_release_archives(directory: Path, tag: str, package: str, version: str, source_sha: str) -> list[Path]:
    """Check downloaded release files against language-release.json; return the wheel and sdist paths."""
    manifest_path = directory / LANGUAGE_RELEASE_MANIFEST
    manifest_bytes = manifest_path.read_bytes()
    try:
        manifest = json.loads(manifest_bytes)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"{LANGUAGE_RELEASE_MANIFEST} is invalid JSON") from error
    if not isinstance(manifest, dict):
        raise ValueError(f"{LANGUAGE_RELEASE_MANIFEST} must be an object")
    expected_identity = {"language": "python", "package": package, "version": version, "tag": tag}
    actual_identity = {name: manifest.get(name) for name in expected_identity}
    if actual_identity != expected_identity:
        raise ValueError(f"{LANGUAGE_RELEASE_MANIFEST} identity {actual_identity} differs from {expected_identity}")
    if not SOURCE_SHA_PATTERN.fullmatch(source_sha):
        raise ValueError(f"expected source SHA must be a full commit SHA: {source_sha!r}")
    manifest_source_sha = manifest.get("sourceSha")
    if not isinstance(manifest_source_sha, str) or not SOURCE_SHA_PATTERN.fullmatch(manifest_source_sha):
        raise ValueError(f"{LANGUAGE_RELEASE_MANIFEST} sourceSha must be a full commit SHA")
    if manifest_source_sha != source_sha:
        raise ValueError(f"{LANGUAGE_RELEASE_MANIFEST} sourceSha {manifest_source_sha} differs from tag commit {source_sha}")
    artifacts = manifest.get("artifacts")
    if (not isinstance(artifacts, dict) or len(artifacts) != 2 or
            any(not isinstance(name, str) or not isinstance(digest, str) or "/" in name or "\\" in name
                or name.startswith(".") for name, digest in artifacts.items())):
        raise ValueError(f"{LANGUAGE_RELEASE_MANIFEST} must list two archive digests")
    wheels = [name for name in artifacts if name.endswith(".whl")]
    sdists = [name for name in artifacts if name.endswith(".tar.gz")]
    if len(wheels) != 1 or len(sdists) != 1:
        raise ValueError(f"{LANGUAGE_RELEASE_MANIFEST} must list one wheel and one sdist")
    expected_names = set(artifacts) | {name + ".sha256" for name in artifacts} | {
        LANGUAGE_RELEASE_MANIFEST, LANGUAGE_RELEASE_MANIFEST + ".sha256"}
    entries = list(directory.iterdir())
    if any(entry.is_symlink() or not entry.is_file() for entry in entries):
        raise ValueError("downloaded release directory contains non-regular files")
    if {entry.name for entry in entries} != expected_names:
        raise ValueError("downloaded release directory differs from the release manifest")
    expected_manifest_digest = f"{hashlib.sha256(manifest_bytes).hexdigest()}  {LANGUAGE_RELEASE_MANIFEST}\n"
    if (directory / (LANGUAGE_RELEASE_MANIFEST + ".sha256")).read_text(encoding="utf-8") != expected_manifest_digest:
        raise ValueError(f"{LANGUAGE_RELEASE_MANIFEST}.sha256 differs from the downloaded manifest")
    for name, digest in artifacts.items():
        actual_digest = hashlib.sha256((directory / name).read_bytes()).hexdigest()
        if actual_digest != digest:
            raise ValueError(f"{name} SHA-256 differs from {LANGUAGE_RELEASE_MANIFEST}")
        if (directory / (name + ".sha256")).read_text(encoding="utf-8") != f"{digest}  {name}\n":
            raise ValueError(f"{name}.sha256 differs from {LANGUAGE_RELEASE_MANIFEST}")
    return [directory / wheels[0], directory / sdists[0]]


def release_mutation_state(asset_names: list[str] | None, built_source_sha: str, trusted_source_sha: str,
                           remote_tag_sha: str) -> str:
    """Return absent, incomplete, or complete; complete wins before source checks so stale reruns never modify it."""
    if asset_names is not None and "language-release.complete" in asset_names:
        return "complete"
    if not SOURCE_SHA_PATTERN.fullmatch(trusted_source_sha):
        raise ValueError(f"release source must be a full commit SHA: {trusted_source_sha!r}")
    if built_source_sha != trusted_source_sha:
        raise ValueError(f"build artifact source {built_source_sha} differs from release source {trusted_source_sha}; "
                         "rerun the whole workflow instead of a stale publish job")
    if remote_tag_sha and remote_tag_sha != trusted_source_sha:
        raise ValueError(f"remote tag commit {remote_tag_sha} differs from release source {trusted_source_sha}")
    return "absent" if asset_names is None else "incomplete"


def verify_existing_archives(existing_directory: Path, dist_directory: Path) -> None:
    """Require archives already on an incomplete GitHub release to equal the rebuilt archives byte for byte."""
    for existing in sorted(existing_directory.iterdir()):
        rebuilt = dist_directory / existing.name
        if existing.is_symlink() or not existing.is_file() or not rebuilt.is_file():
            raise ValueError(f"incomplete GitHub release has {existing.name}, which this build did not produce")
        if hashlib.sha256(existing.read_bytes()).digest() != hashlib.sha256(rebuilt.read_bytes()).digest():
            raise ValueError(f"incomplete GitHub release has a different {existing.name}; delete that release to "
                             "rebuild it, because a GitHub-first release has no registry copy to compare")


def split_connector_language_tag(tag: str) -> tuple[str, str, str] | None:
    """Return the connector directory, language, and stable version of a connector language release tag, or None."""
    match = CONNECTOR_LANGUAGE_TAG_PATTERN.fullmatch(tag)
    if match is None or not is_connector_directory(match["directory"]):
        return None
    return match["directory"], match["language"], match["version"]


def select_connector_release_repairs(inventory: dict[str, list[str]], limit: int, *,
                                     release_created_at: dict[str, str], directory: str | None,
                                     unsupported_reason, check_limit: int = CONNECTOR_RELEASE_CHECK_LIMIT,
                                     known_unsupported: dict[str, str] | None = None) -> dict[str, list[dict[str, str]]]:
    """Queue complete connector language releases that lack connector-release.json, newest release first.

    ``unsupported_reason(item)`` returns why main's tooling cannot describe the tagged source, or None. Such
    releases predate a manifest rule and stay without the file. ``known_unsupported`` maps tags an earlier run
    with the same tooling found unsupported to their reasons; they are not checked again, because a tag's source
    never changes. At most ``check_limit`` tags are checked per run, so each plan stays bounded. Without
    ``directory``, at most ``limit`` releases are selected; a targeted repair selects the directory's whole
    backlog up to the GitHub job limit. Unselected, unchecked tags wait for a later run.
    """
    if limit < 1:
        raise ValueError("connector release repair limit must be positive")
    if check_limit < 1:
        raise ValueError("connector release check limit must be positive")
    if directory is not None and not is_connector_directory(directory):
        raise ValueError(f"repair directory is not a connector directory: {directory}")
    candidates: list[dict[str, str]] = []
    for tag, assets in inventory.items():
        release = split_connector_language_tag(tag)
        if (release is None or LANGUAGE_RELEASE_COMPLETE not in assets
                or all(name in assets for name in CONNECTOR_RELEASE_METADATA_ASSETS)
                or directory not in (None, release[0])):
            continue
        candidates.append({"directory": release[0], "language": release[1], "version": release[2], "tag": tag})
    # A tag without a recorded creation time sorts after every dated tag.
    candidates.sort(key=lambda item: (release_created_at.get(item["tag"], ""), item["tag"]), reverse=True)
    capacity = MAXIMUM_GITHUB_MATRIX_JOBS if directory is not None else min(limit, MAXIMUM_GITHUB_MATRIX_JOBS)
    selected: list[dict[str, str]] = []
    waiting: list[dict[str, str]] = []
    unsupported: list[dict[str, str]] = []
    check_failed: list[dict[str, str]] = []
    checked_count = 0
    for item in candidates:
        known_reason = (known_unsupported or {}).get(item["tag"])
        if known_reason is not None:
            unsupported.append({**item, "reason": known_reason})
            continue
        if len(selected) >= capacity or checked_count >= check_limit:
            waiting.append(item)
            continue
        checked_count += 1
        try:
            reason = unsupported_reason(item)
        except ReleaseSourceCheckError as error:
            # Never cached: the next run checks the tag again.
            print(f"::warning::{error}; checking {item['tag']} again next run", file=sys.stderr)
            check_failed.append({**item, "reason": str(error)})
            continue
        if reason is None:
            selected.append(item)
        else:
            unsupported.append({**item, "reason": reason})
    return {"selected": selected, "waiting": waiting, "unsupported": unsupported, "check_failed": check_failed}


def read_known_unsupported(path: Path) -> dict[str, str]:
    """Read the tag-to-reason map an earlier run cached, or an empty map when there is none."""
    if not path.is_file():
        return {}
    known = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(known, dict) or any(not isinstance(tag, str) or not isinstance(reason, str)
                                          for tag, reason in known.items()):
        raise ValueError(f"{path} must map release tags to unsupported reasons")
    return known


def write_known_unsupported(path: Path, selection: dict[str, list[dict[str, str]]]) -> None:
    """Cache every unsupported candidate of this run; tags that left the backlog drop out."""
    known = {item["tag"]: item["reason"] for item in selection["unsupported"]}
    path.write_text(json.dumps(known, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class ReleaseSourceCheckError(RuntimeError):
    """Git, the file system, or connectorctl failed, so the check says nothing about the tagged source."""


def connector_release_unsupported_reason(connectorctl: str, item: dict[str, str], *, run=subprocess.run) -> str | None:
    """Run main's release-artifact on the tagged manifest, as the repair job does, and return why it rejects it.

    Returns None when the tag is repairable. Only a definite rejection returns a reason: connectorctl exits with
    RELEASE_SOURCE_REJECTED_EXIT_CODE, or ``git ls-tree`` shows the tag lacks a file the repair needs. Any other
    failure raises ReleaseSourceCheckError, so the tag is checked again next run. connectorctl reads Studio UI from
    the parsed manifest: when it exits with UI_ARTIFACT_REQUIRED_EXIT_CODE, a placeholder stands in for the UI
    tarball, which only the repair job builds.
    """
    tag, directory = item["tag"], item["directory"]
    paths = ["catalog.yaml", f"{directory}/connector.yaml", f"{directory}/ui/package-lock.json",
             *(f"{directory}/{package_file}" for package_file in LANGUAGE_PACKAGE_FILES.values())]
    listing = run(("git", "ls-tree", "--name-only", tag, "--", *paths), capture_output=True, text=True, check=False)
    if listing.returncode != 0:
        raise ReleaseSourceCheckError(f"git ls-tree {tag} failed: {listing.stderr.strip()[:200]}")
    present = set(listing.stdout.splitlines())
    for required in ("catalog.yaml", f"{directory}/connector.yaml"):
        if required not in present:
            return f"{tag} has no {required}"
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary) / "source"
        for path in sorted(present - {f"{directory}/ui/package-lock.json"}):
            source = run(("git", "show", f"{tag}:{path}"), capture_output=True, check=False)
            if source.returncode != 0:
                raise ReleaseSourceCheckError(f"git show {tag}:{path} failed")
            destination = root / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(source.stdout)
        manifest = root / directory / "connector.yaml"
        check = Path(temporary) / "release-check"
        check.mkdir()
        arguments = [connectorctl, "release-artifact", "--manifest", str(manifest), "--language", item["language"],
                     "--version", item["version"], "--tag", tag, "--source-sha", "0" * 40,
                     "--output", str(check / CONNECTOR_RELEASE_METADATA),
                     "--digest-output", str(check / (CONNECTOR_RELEASE_METADATA + ".sha256"))]
        result = run(tuple(arguments), capture_output=True, text=True, check=False)
        if result.returncode == UI_ARTIFACT_REQUIRED_EXIT_CODE:
            if f"{directory}/ui/package-lock.json" not in present:
                return f"{tag} declares spec.studio without {directory}/ui/package-lock.json"
            placeholder = check / CONNECTOR_UI_ARTIFACT
            placeholder.write_bytes(b"placeholder")
            (check / (CONNECTOR_UI_ARTIFACT + ".sha256")).write_text(
                f"{hashlib.sha256(b'placeholder').hexdigest()}  {CONNECTOR_UI_ARTIFACT}\n", encoding="utf-8")
            arguments += ["--ui-artifact", str(placeholder), "--ui-digest", str(placeholder) + ".sha256"]
            result = run(tuple(arguments), capture_output=True, text=True, check=False)
    message = (result.stderr.strip().splitlines() or ["connectorctl reported no error"])[-1].replace(str(root) + "/", "")
    if result.returncode == 0:
        return None
    if result.returncode == RELEASE_SOURCE_REJECTED_EXIT_CODE:
        return message
    missing_package_files = [f"{directory}/{package_file}" for package_file in LANGUAGE_PACKAGE_FILES.values()
                             if f"{directory}/{package_file}" not in present and f"{directory}/{package_file}" in message]
    if result.returncode == LANGUAGE_PACKAGE_FILE_MISSING_EXIT_CODE and missing_package_files:
        # git ls-tree confirms the tag lacks the file connectorctl names; otherwise the snapshot lost it.
        return f"{tag} declares a language without {missing_package_files[0]}"
    raise ReleaseSourceCheckError(f"connectorctl release-artifact exited {result.returncode} for {tag}: {message}")


def write_connector_release_repair_outputs(output_path: Path, selection: dict[str, list[dict[str, str]]]) -> None:
    with output_path.open("a", encoding="utf-8") as output:
        output.write("connector_release_repair_matrix="
                     f"{json.dumps({'include': selection['selected']}, separators=(',', ':'))}\n")
        output.write(f"connector_release_repair_count={len(selection['selected'])}\n")


def write_connector_release_repair_summary(path: Path, selection: dict[str, list[dict[str, str]]]) -> None:
    with path.open("a", encoding="utf-8") as output:
        output.write("## Connector release metadata repairs\n\n")
        for status in ("selected", "waiting", "check_failed"):
            tags = [item["tag"] for item in selection[status]]
            output.write(f"- {status}: {len(tags)} — {', '.join(tags) or 'none'}\n")
        output.write(f"- unsupported: {len(selection['unsupported'])}\n")
        for item in selection["unsupported"]:
            output.write(f"  - {item['tag']}: {item['reason']}\n")
        output.write("\n")


def attach_missing_release_assets(tag: str, assets: list[Path], published_names: frozenset[str] | None, *,
                                  download, upload) -> list[str]:
    """Upload, in order, each asset a complete language release lacks; return the uploaded names.

    An asset the release already has must equal the local file byte for byte. Every existing asset is compared
    before any upload, so a mismatch fails without changing the release; existing assets are never replaced.
    """
    if published_names is None:
        raise ValueError(f"release {tag} does not exist")
    if LANGUAGE_RELEASE_COMPLETE not in published_names:
        raise ValueError(f"release {tag} has no {LANGUAGE_RELEASE_COMPLETE}; its publish job completes it instead")
    if len({asset.name for asset in assets}) != len(assets):
        raise ValueError("release assets must have distinct names")
    missing: list[Path] = []
    for asset in assets:
        if asset.name not in published_names:
            missing.append(asset)
        elif download(tag, asset.name) != asset.read_bytes():
            raise ValueError(f"{tag} already has a different {asset.name}; existing release assets are never "
                             "replaced, so inspect the release and delete that asset to repair it")
    for asset in missing:
        upload(tag, asset)
    return [asset.name for asset in missing]


def download_release_asset(repository: str, tag: str, name: str) -> bytes:
    with tempfile.TemporaryDirectory() as temporary:
        subprocess.run(("gh", "release", "download", tag, "--repo", repository, "--dir", temporary,
                        "--pattern", name), check=True)
        return (Path(temporary) / name).read_bytes()


def upload_release_asset(repository: str, tag: str, asset: Path) -> None:
    # Without --clobber, an asset another run added meanwhile fails the upload instead of being replaced.
    subprocess.run(("gh", "release", "upload", tag, "--repo", repository, str(asset)), check=True)


def pypi_published_language_tags(items: list[dict[str, str]], completed_tags: set[str], *,
                                 release_exists=has_pypi_release_files) -> set[str]:
    """Return each package's latest completed Python tag that PyPI serves; a failed lookup omits it."""
    published: set[str] = set()
    for item in items:
        if item["language"] != "python":
            continue
        prefix = item["tag_prefix"]
        versions = [tag[len(prefix):] for tag in completed_tags
                    if tag.startswith(prefix) and STABLE_VERSION_PATTERN.fullmatch(tag[len(prefix):])]
        if not versions:
            continue
        latest = max(versions, key=lambda version: tuple(int(part) for part in version[1:].split(".")))
        try:
            if release_exists(item["package"], latest):
                published.add(prefix + latest)
        except RuntimeError as error:
            print(f"::warning::{error}; the catalog shows the GitHub install for {prefix + latest}", file=sys.stderr)
    return published


def summarize(expected: list[dict[str, str]], results_directory: Path, deferred: list[dict[str, str]],
              rejected: list[dict[str, str]] = ()) -> dict[str, object]:
    """Classify each selected, deferred, and rejected language release; a rejected one is failed with its reason."""
    results: dict[str, dict[str, str]] = {}
    for result_file in results_directory.rglob("release-result.json"):
        result = json.loads(result_file.read_text(encoding="utf-8"))
        tag = result["tag"]
        if tag in results:
            raise ValueError(f"duplicate release result: {tag}")
        results[tag] = result
    published: list[str] = []
    pypi_pending: list[str] = []
    pypi_pending_reasons: dict[str, str] = {}
    deferred_tags: list[str] = []
    deferred_reasons: dict[str, str] = {}
    failed: list[str] = []
    failed_reasons: dict[str, str] = {}
    for item in rejected:
        tag = item["tag_prefix"] + item["version"]
        failed.append(tag)
        failed_reasons[tag] = item.get("reject_reason", "unspecified")
    for item in deferred:
        tag = item["tag_prefix"] + item["version"]
        if item.get("github_released"):
            pypi_pending.append(tag)
            pypi_pending_reasons[tag] = item.get("defer_reason", "unspecified")
        else:
            deferred_tags.append(tag)
            deferred_reasons[tag] = item.get("defer_reason", "unspecified")
    for item in expected:
        tag = item["tag_prefix"] + item["version"]
        result = results.get(tag, {"status": "failed"})
        status = result["status"]
        if status == "published":
            published.append(tag)
        elif status == "pypi_pending" or (status == "deferred" and item.get("github_released")):
            pypi_pending.append(tag)
            pypi_pending_reasons[tag] = result.get("reason") or "unspecified"
        elif status == "deferred":
            deferred_tags.append(tag)
            deferred_reasons[tag] = result.get("reason") or "unspecified"
        else:
            failed.append(tag)
    return {"published": published, "pypi_pending": pypi_pending, "pypi_pending_reasons": pypi_pending_reasons,
            "deferred": deferred_tags, "deferred_reasons": deferred_reasons, "failed": failed,
            "failed_reasons": failed_reasons,
            "pending_count": len(pypi_pending) + len(deferred_tags) + len(failed)}


def write_go_selection_summary(path: Path, go_selection: dict[str, list[dict[str, str]]]) -> None:
    with path.open("a", encoding="utf-8") as output:
        output.write("## Go releases\n\n")
        for status in ("selected", "deferred"):
            tags = [item["tag_prefix"] + item["version"] for item in go_selection[status]]
            label = "deferred (go_release_cap)" if status == "deferred" else status
            output.write(f"- {label}: {len(tags)} — {', '.join(tags) or 'none'}\n")
        output.write("\n")


def write_step_summary(path: Path, summary: dict[str, object]) -> None:
    with path.open("a", encoding="utf-8") as output:
        output.write("## Language releases\n\n")
        for status, reasons in (("published", None), ("pypi_pending", "pypi_pending_reasons"),
                                ("deferred", "deferred_reasons"), ("failed", "failed_reasons")):
            tags = summary[status]
            reason_by_tag = summary.get(reasons, {}) if reasons else {}
            labels = [f"{tag} ({reason_by_tag[tag]})" if tag in reason_by_tag else tag for tag in tags]
            output.write(f"- {status}: {len(tags)} — {', '.join(labels) or 'none'}\n")
        output.write(f"- pending: {summary['pending_count']}\n")


def read_language_matrix(matrix_output: Path) -> tuple[dict[str, str], list[dict[str, str]]]:
    entries = dict(line.split("=", 1) for line in matrix_output.read_text(encoding="utf-8").splitlines())
    return entries, json.loads(entries["language_matrix"])["include"]


def main() -> int:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    select_parser = commands.add_parser("select")
    select_parser.add_argument("--matrix-output", type=Path, required=True)
    select_parser.add_argument("--github-output", type=Path, required=True)
    select_parser.add_argument("--first-publish-limit", type=int, default=PYPI_FIRST_PUBLISH_LIMIT)
    select_parser.add_argument("--github-release-limit", type=int, default=GITHUB_FIRST_RELEASE_LIMIT)
    select_parser.add_argument("--go-release-limit", type=int, default=GO_RELEASE_LIMIT)
    select_parser.add_argument("--pending-upload-directory",
                               help="upload only this connector directory's pending PyPI versions")
    select_parser.add_argument("--skip-pending-pypi", action="store_true",
                               help="leave historical PyPI retries to the standalone workflow")
    pending_parser = commands.add_parser("select-pending-pypi")
    pending_parser.add_argument("--github-output", type=Path, required=True)
    pending_parser.add_argument("--selection-output", type=Path, required=True)
    pending_parser.add_argument("--first-publish-limit", type=int, default=PYPI_FIRST_PUBLISH_LIMIT)
    pending_parser.add_argument("--pending-upload-directory")
    repairs_parser = commands.add_parser("select-connector-release-repairs")
    repairs_parser.add_argument("--connectorctl", required=True, help="main's connectorctl binary")
    repairs_parser.add_argument("--github-output", type=Path, required=True)
    repairs_parser.add_argument("--limit", type=int, default=CONNECTOR_RELEASE_REPAIR_LIMIT)
    repairs_parser.add_argument("--directory", help="repair only this connector directory's releases, all of them")
    repairs_parser.add_argument("--check-limit", type=int, default=CONNECTOR_RELEASE_CHECK_LIMIT,
                                help="maximum tagged manifests to check in this run")
    repairs_parser.add_argument("--unsupported-cache", type=Path,
                                help="tags that an earlier run with the same tooling found unsupported")
    repairs_parser.add_argument("--unsupported-cache-output", type=Path,
                                help="where an untargeted run writes every unsupported tag it knows")
    attach_parser = commands.add_parser("attach-missing-release-assets")
    attach_parser.add_argument("--repository", required=True)
    attach_parser.add_argument("--tag", required=True)
    attach_parser.add_argument("assets", nargs="+", type=Path, help="files in upload order")
    completed_parser = commands.add_parser("completed-language-tags")
    completed_parser.add_argument("--output", type=Path, required=True)
    completed_parser.add_argument("--go-output", type=Path)
    pypi_tags_parser = commands.add_parser("pypi-published-language-tags")
    pypi_tags_parser.add_argument("--matrix-output", type=Path, required=True)
    pypi_tags_parser.add_argument("--completed-language-tags", type=Path, required=True)
    pypi_tags_parser.add_argument("--output", type=Path, required=True)
    registry_version_parser = commands.add_parser("registry-version-state")
    registry_version_parser.add_argument("--language", choices=("java", "rust"), required=True)
    registry_version_parser.add_argument("--package", required=True)
    registry_version_parser.add_argument("--version", required=True)
    registry_version_parser.add_argument("--github-output", type=Path, required=True)
    for name in ("publish-registry-package", "publish-language-candidate"):
        registry_publish_parser = commands.add_parser(name)
        registry_publish_parser.add_argument("--language", choices=("java", "rust"), required=True)
        registry_publish_parser.add_argument("--package", required=True)
        registry_publish_parser.add_argument("--version", required=True)
        registry_publish_parser.add_argument("--dist", type=Path, required=True)
        registry_publish_parser.add_argument("--maven-metadata", type=Path)
        registry_publish_parser.add_argument("--component-path", type=Path)
    verify_maven_parser = commands.add_parser("verify-maven-publication")
    verify_maven_parser.add_argument("--package", required=True)
    verify_maven_parser.add_argument("--version", required=True)
    verify_maven_parser.add_argument("--maven-metadata", type=Path, required=True)
    verify_maven_parser.add_argument("--component-path", type=Path, required=True)
    limit_parser = commands.add_parser("check-project-limit")
    limit_parser.add_argument("--repository", required=True)
    limit_parser.add_argument("--run-id", required=True)
    limit_parser.add_argument("--github-output", type=Path, required=True)
    publish_parser = commands.add_parser("publish-pypi")
    publish_parser.add_argument("--github-output", type=Path, required=True)
    publish_parser.add_argument("assets", nargs="+")
    pending_notes_parser = commands.add_parser("pending-pypi-notes")
    pending_notes_parser.add_argument("--notes", type=Path, required=True)
    pending_notes_parser.add_argument("--repository", required=True)
    pending_notes_parser.add_argument("--tag", required=True)
    pending_notes_parser.add_argument("--package", required=True)
    pending_notes_parser.add_argument("--version", required=True)
    pending_notes_parser.add_argument("--directory", required=True)
    pending_notes_parser.add_argument("--wheel", type=Path, required=True)
    published_notes_parser = commands.add_parser("published-pypi-notes")
    published_notes_parser.add_argument("--notes", type=Path, required=True)
    published_notes_parser.add_argument("--output", type=Path, required=True)
    published_notes_parser.add_argument("--package", required=True)
    published_notes_parser.add_argument("--version", required=True)
    archives_parser = commands.add_parser("verify-release-archives")
    archives_parser.add_argument("--directory", type=Path, required=True)
    archives_parser.add_argument("--tag", required=True)
    archives_parser.add_argument("--package", required=True)
    archives_parser.add_argument("--version", required=True)
    archives_parser.add_argument("--source-sha", required=True)
    mutation_parser = commands.add_parser("check-release-mutation")
    mutation_parser.add_argument("--release-assets", required=True, help="JSON asset-name list, or null")
    mutation_parser.add_argument("--built-plan", type=Path, required=True)
    mutation_parser.add_argument("--trusted-plan", type=Path, required=True)
    mutation_parser.add_argument("--remote-tag-sha", default="")
    mutation_parser.add_argument("--github-output", type=Path, required=True)
    existing_parser = commands.add_parser("verify-existing-archives")
    existing_parser.add_argument("--existing", type=Path, required=True)
    existing_parser.add_argument("--dist", type=Path, required=True)
    summary_parser = commands.add_parser("summarize")
    summary_parser.add_argument("--selection", type=Path, required=True)
    summary_parser.add_argument("--results-directory", type=Path, required=True)
    summary_parser.add_argument("--github-output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "select":
            entries, items = read_language_matrix(args.matrix_output)
            try:
                completed_go_tags: set[str] | None = list_completed_go_tags()
            except RuntimeError as error:
                print(f"::warning::{error}; every tagged Go version takes a release slot", file=sys.stderr)
                completed_go_tags = None
            go_selection = select_go_releases(json.loads(entries["matrix"])["include"], args.go_release_limit,
                                              completed_go_tags)
            deferred_go_directories = frozenset(item["directory"] for item in go_selection["deferred"])
            if go_selection["deferred"]:
                print(f"::notice::Deferred {len(go_selection['deferred'])} Go releases beyond the per-run limit of "
                      f"{args.go_release_limit}; a later run releases them with their language packages.")
            try:
                completed_tags = list_completed_language_tags()
            except RuntimeError as error:
                print(f"::warning::{error}; deferring language selection without blocking Go releases", file=sys.stderr)
                for item in items:
                    item["defer_reason"] = "release_inventory_unavailable"
                selection = {"updates": [], "first": [], "github_first": [], "pypi_pending": [], "deferred": items,
                             "rejected": [],
                             "pending_count": len(items)}
            else:
                selection = select_release_matrices(items, args.first_publish_limit,
                                                    github_release_limit=args.github_release_limit,
                                                    completed_tags=completed_tags,
                                                    deferred_go_directories=deferred_go_directories,
                                                    release_created_at=read_release_created_at(),
                                                    pending_upload_directory=args.pending_upload_directory,
                                                    include_pending_pypi=not args.skip_pending_pypi)
            selection["go_deferred"] = go_selection["deferred"]
            write_selection_outputs(args.github_output, selection, go_selection)
            if os.environ.get("GITHUB_STEP_SUMMARY"):
                write_go_selection_summary(Path(os.environ["GITHUB_STEP_SUMMARY"]), go_selection)
            Path(os.environ.get("LANGUAGE_SELECTION_PATH", "/tmp/language-selection.json")).write_text(
                json.dumps(selection) + "\n", encoding="utf-8")
            print(f"Go release selection: {len(go_selection['selected'])} selected, "
                  f"{len(go_selection['deferred'])} deferred")
            print(f"Language release selection: {len(selection['updates'])} updates, "
                  f"{len(selection['first'])} first publishes, {len(selection['github_first'])} GitHub-first "
                  f"Python releases, {len(selection['pypi_pending'])} pending PyPI uploads, "
                  f"{len(selection['deferred'])} deferred, {len(selection['rejected'])} rejected")
        elif args.command == "registry-version-state":
            is_published = has_registry_version(args.language, args.package, args.version)
            with args.github_output.open("a", encoding="utf-8") as output:
                output.write(f"published={'true' if is_published else 'false'}\n")
            print(f"{args.package} {args.version} {'is already' if is_published else 'is not yet'} "
                  f"published for {args.language}")
        elif args.command in {"publish-registry-package", "publish-language-candidate"}:
            publish_registry_package(args.language, args.package, args.version, args.dist, args.maven_metadata,
                                     args.component_path, wait_for_registry=args.command == "publish-language-candidate")
        elif args.command == "verify-maven-publication":
            verify_maven_publication(args.package, args.version.removeprefix("v"), args.maven_metadata, args.component_path)
        elif args.command == "select-pending-pypi":
            if args.first_publish_limit < 0:
                raise ValueError("PyPI first publish limit must not be negative")
            if args.pending_upload_directory is not None and not is_connector_directory(args.pending_upload_directory):
                raise ValueError(f"pending upload directory is not a connector directory: {args.pending_upload_directory}")
            deferred: list[dict[str, str]] = []
            pending = select_pending_pypi_uploads(
                list_completed_language_tags(), args.first_publish_limit, deferred,
                release_created_at=read_release_created_at(), release_package=read_release_package,
                project_exists=has_registry_project, pypi_release_exists=has_pypi_release_files,
                pending_upload_directory=args.pending_upload_directory)
            defer_beyond_matrix_limit([pending], deferred)
            write_pending_pypi_selection_outputs(args.github_output, pending, deferred)
            args.selection_output.write_text(json.dumps({"updates": [], "first": [], "github_first": [],
                                                         "pypi_pending": pending, "deferred": deferred}) + "\n",
                                             encoding="utf-8")
            print(f"Pending PyPI uploads: {len(pending)} queued, {len(deferred)} deferred")
        elif args.command == "select-connector-release-repairs":
            try:
                inventory = read_release_inventory()
            except RuntimeError as error:
                print(f"::warning::{error}; a later run repairs connector release metadata", file=sys.stderr)
                inventory = {}
            known_unsupported = read_known_unsupported(args.unsupported_cache) if args.unsupported_cache else {}
            repairs = select_connector_release_repairs(
                inventory, args.limit, release_created_at=read_release_created_at(), directory=args.directory,
                unsupported_reason=lambda item: connector_release_unsupported_reason(args.connectorctl, item),
                check_limit=args.check_limit, known_unsupported=known_unsupported)
            if args.unsupported_cache_output and args.directory is None and inventory:
                # A targeted run sees one directory and an unavailable inventory sees none, so neither writes it.
                write_known_unsupported(args.unsupported_cache_output, repairs)
            write_connector_release_repair_outputs(args.github_output, repairs)
            if os.environ.get("GITHUB_STEP_SUMMARY"):
                write_connector_release_repair_summary(Path(os.environ["GITHUB_STEP_SUMMARY"]), repairs)
            print(f"Connector release metadata repairs: {len(repairs['selected'])} selected, "
                  f"{len(repairs['waiting'])} waiting, {len(repairs['unsupported'])} unsupported, "
                  f"{len(repairs['check_failed'])} check failures")
        elif args.command == "attach-missing-release-assets":
            uploaded = attach_missing_release_assets(
                args.tag, args.assets, release_assets(args.tag),
                download=lambda tag, name: download_release_asset(args.repository, tag, name),
                upload=lambda tag, asset: upload_release_asset(args.repository, tag, asset))
            print(f"Attached to {args.tag}: {', '.join(uploaded) or 'nothing; every asset was already identical'}")
        elif args.command == "completed-language-tags":
            inventory = read_release_inventory()
            language_tags = {tag for tag, assets in inventory.items() if "language-release.complete" in assets}
            args.output.write_text("\n".join(sorted(language_tags)) + "\n", encoding="utf-8")
            if args.go_output:
                go_tags = {tag for tag, assets in inventory.items() if CONNECTOR_RELEASE_COMPLETE in assets}
                args.go_output.write_text("\n".join(sorted(go_tags)) + "\n", encoding="utf-8")
        elif args.command == "pypi-published-language-tags":
            _, items = read_language_matrix(args.matrix_output)
            completed_tags = {line for line in args.completed_language_tags.read_text(encoding="utf-8").splitlines() if line}
            published = pypi_published_language_tags(items, completed_tags)
            args.output.write_text("".join(f"{tag}\n" for tag in sorted(published)), encoding="utf-8")
        elif args.command == "check-project-limit":
            if has_run_project_limit_artifact(args.repository, args.run_id):
                with args.github_output.open("a", encoding="utf-8") as output:
                    output.write("status=deferred\nreason=project_creation_limit\n")
                print("::notice::Deferred: this run has already hit the PyPI project-creation limit.")
        elif args.command == "publish-pypi":
            status = publish_pypi(args.assets)
            with args.github_output.open("a", encoding="utf-8") as output:
                output.write(f"status={status}\n")
        elif args.command == "pending-pypi-notes":
            block = pending_pypi_notes_block(args.repository, args.tag, args.package, args.version, args.directory,
                                             args.wheel.name)
            args.notes.write_text(add_pending_pypi_notes(args.notes.read_text(encoding="utf-8"), block), encoding="utf-8")
        elif args.command == "published-pypi-notes":
            args.output.write_text(published_pypi_notes(args.notes.read_text(encoding="utf-8"), args.package,
                                                        args.version), encoding="utf-8")
        elif args.command == "verify-release-archives":
            archives = verify_release_archives(args.directory, args.tag, args.package, args.version, args.source_sha)
            print("\n".join(str(archive) for archive in archives))
        elif args.command == "check-release-mutation":
            asset_names = json.loads(args.release_assets)
            if asset_names is not None and (not isinstance(asset_names, list)
                                            or any(not isinstance(name, str) for name in asset_names)):
                raise ValueError("release assets must be a JSON list of names or null")
            state = release_mutation_state(
                asset_names, json.loads(args.built_plan.read_text(encoding="utf-8"))["source_sha"],
                json.loads(args.trusted_plan.read_text(encoding="utf-8"))["source_sha"], args.remote_tag_sha)
            has_archives = any(name.endswith((".whl", ".tar.gz", ".tgz")) and name != CONNECTOR_UI_ARTIFACT
                               for name in asset_names or [])
            with args.github_output.open("a", encoding="utf-8") as output:
                output.write(f"release_state={state}\nhas_archives={str(has_archives).lower()}\n")
            print(f"Release state: {state}")
        elif args.command == "verify-existing-archives":
            verify_existing_archives(args.existing, args.dist)
        else:
            selection = json.loads(args.selection.read_text(encoding="utf-8"))
            expected = (selection["updates"] + selection["first"] + selection.get("github_first", [])
                        + selection.get("pypi_pending", []))
            summary = summarize(expected, args.results_directory, selection["deferred"],
                                selection.get("rejected", []))
            with args.github_output.open("a", encoding="utf-8") as output:
                output.write(f"result={json.dumps(summary, separators=(',', ':'))}\n")
                output.write(f"pending_count={summary['pending_count']}\n")
                output.write(f"published_count={len(summary['published'])}\n")
            write_step_summary(Path(os.environ["GITHUB_STEP_SUMMARY"]), summary)
            print(json.dumps(summary))
    except (OSError, ValueError, RuntimeError, KeyError, json.JSONDecodeError, ET.ParseError,
            http.client.HTTPException, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
