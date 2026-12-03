# Connector Package Versioning and Releases

The repository publishes the Connector Go SDK and each connector as a separate
Go module, and versions and releases each module on its own. A Dex application
depends only on the connector modules it uses, and a change to one connector
releases only that connector.

Python, TypeScript, Java, and Rust SDKs and connector packages have independent
versions.

| Language | Registry | SDK directory and package | Connector directory and default package |
| --- | --- | --- | --- |
| Python | PyPI | `sdkpython/` · `dex-connectors-sdk` | `python/` · `dex-connector-<slug>` |
| TypeScript | npm | `sdkts/` · `@superdurable/connectors-sdk` | `typescript/` · `@superdurable/connector-<slug>` |
| Java | Maven Central | `sdkjava/` · `io.superdurable:dex-connectors-sdk` | `java/` · `io.superdurable:dex-connector-<slug>` |
| Rust | crates.io | `sdkrust/` · `dex-connectors-sdk` | `rust/` · `dex-connector-<slug>` |

The slug replaces directory separators below `connectors/` with hyphens.
A manifest package override may change the distribution name.

## Module and tag identity

The module directory determines the Git tag prefix:

- `sdkgo` uses `sdkgo/vMAJOR.MINOR.PATCH`.
- `sdkpython` uses `sdkpython/vMAJOR.MINOR.PATCH`.
- `sdkts` uses `sdkts/vMAJOR.MINOR.PATCH`.
- `sdkjava` uses `sdkjava/vMAJOR.MINOR.PATCH`.
- `sdkrust` uses `sdkrust/vMAJOR.MINOR.PATCH`.
- `connectors/linkedin` uses `connectors/linkedin/go/vMAJOR.MINOR.PATCH`.
- `connectors/openai` uses `connectors/openai/go/vMAJOR.MINOR.PATCH`.
- Company-owned families keep independent modules below one directory, such as
  `connectors/google/gmail` and `connectors/google/spreadsheet`.
- Python, TypeScript, Java, and Rust packages append
  `/<language>/vMAJOR.MINOR.PATCH` to their connector directory, for example
  `connectors/google/gmail/java/v0.1.0` and `connectors/google/gmail/rust/v0.1.0`.
- `connectorsmcp` uses `connectorsmcp/vMAJOR.MINOR.PATCH` on release commits
  off `main`; see
  [Connectors MCP server releases](#connectors-mcp-server-releases).

Each connector manifest declares that connector's own `metadata.version`. It
is independent of every other connector's version and of the Connector SDK
version. Changing it requests an automatic release of that connector after
merge. Leaving it unchanged explicitly defers release, even when connector code
changes. Directory-prefixed Git tags record completed releases. Generated Go
application APIs do not expose the release version.

`spec.languages.<language>.version` is each package's release source. It must
match the version in `pyproject.toml`, `package.json`, `gradle.properties`, or
`Cargo.toml` without the leading `v`. A change to one language version releases only
that language. The same patch, minor, major, and `(breaking)` rules apply to
each language independently; a scoped `(breaking: <language>)` marker limits a
breaking change to the named packages, as
[Breaking change markers](#breaking-change-markers) describes. Use
`sdkpython:`, `sdkts:`, `sdkjava:`, and `sdkrust:` for SDK commits and PRs.
Single-connector changes use `connector(<slug>):`.

A connector batch port PR may include five to eight connectors of one language
when each package is a first `v0.1.0` release and passes the shared
[provider conformance scenarios](../conformance/connectors/README.md). Other
release PRs keep one released module per PR. Each language package under review
must cover its declared operation branches against the Go-verified scenarios.
The porter supplies inputs and provider responses, records complete expectations
from Go, and commits the recording. CI verifies exact Go output, every Input
field, and separate 5xx and 429 Retry coverage for each operation.
Before a TypeScript package's first release, its checked-in examples import
connector code from local `src`, because the package name is not published yet.
`make test-typescript-connectors` checks those imports and builds the package.
Every Python, TypeScript, Java, and Rust package must have these fixtures unless
`conformance/exemptions.yaml` exempts its connector; replay fails a package
without them on every event and scope.
The coordinator merges one batch at a time and confirms its Release run
created every package's GitHub release, and published each new npm project,
before merging the next batch. Python first uploads to PyPI may lag behind
their GitHub releases by days because PyPI limits new-project creation rates.
Use `connectors(python):`, `connectors(typescript):`, `connectors(java):`, or
`connectors(rust):` for a batch commit and PR.

GitHub Release titles are human-readable labels. SDK releases use
`<Language> SDK vMAJOR.MINOR.PATCH`. Connector releases and release candidates
use the manifest `metadata.displayName`, the language (`Go`, `Python`,
`TypeScript`, `Java`, or `Rust`), and the version, such as `Zoom Go v0.24.0`,
`Stripe Python v0.1.0`, `Stripe TypeScript v0.1.0`, or
`Stripe Go v0.25.0-rc.1`. `script/release/component_release.py release-title`
is the one place that formats this title for the release workflows.

To bring earlier connector releases to this format, a maintainer runs
`python3 script/release/retitle_connector_releases.py` after fetching `main`.
It prints each connector release with its current and new title, reading the
display name from the manifest on `origin/main`; a legacy tag without a
language directory, such as `connectors/zoom/v0.24.0`, is a Go release, and a
connector whose `connector.yaml` is missing from `main` keeps the display name
of its current title and is listed in a separate section. An unresolvable main
ref, a Git error, or an unreadable or invalid manifest stops the script before
any edit.
Add `--apply` to edit only the titles that differ; it pauses
`--delay-seconds` (default 1) between edits and stops at the first error.

## Choosing a connector version

A connector pull request that should release moves only that connector's
`metadata.version`, one step from its latest release tag:

- a patch, such as `v0.21.0` to `v0.21.1`, for a fix that adds no public API;
- a minor, such as `v0.21.0` to `v0.22.0`, for an addition such as an
  operation, a Trigger, a UI unit, or mocks;
- for a breaking change, the exact `(breaking)` marker, or a scoped
  `(breaking: <language>)` marker when only some language packages break, and
  a minor bump before v1, or a major bump at v1 or later, of each marked
  package;
- for a change that breaks connections, the `(breaking)` marker and a major
  bump, also before v1; see
  [Connection compatibility](#connection-compatibility).

A new connector declares `v0.1.0` for its first release.

The one-time move from each connector's root Go module to `go/` takes exactly
one minor step from the latest reachable old-path Go tag. This includes Slack's
v1 line: its new `go/` path starts at v1.3.0 after v1.2.0. The import path
change makes adoption explicit, so this migration does not add a `/v2` suffix.
Old module paths and tags remain as history; no release is published there.

Every version that a connector's README files pin for its own module, such as
`go get` commands, example tag URLs, and the `release-artifact` command's
`--version` and `--tag`, stays on the manifest version. The exact
package pins, such as `<python package>==X.Y.Z`, `<typescript package>@X.Y.Z`,
`<Maven coordinate>:X.Y.Z`, and `<crate> = "=X.Y.Z"`, stay on the declared
package versions. A test enforces these rules.

`connectorctl` and the release workflow reject a version that is not a stable
semantic version or is behind the connector's latest reachable tag, a release
that breaks connections without a major bump, and a `(breaking)` release with
too small a bump. They accept a version that skips a step and a first release
other than `v0.1.0`, so review checks both.

### Bumping versions with connectorctl

`connectorctl bump` writes a connector's next versions into every file that
declares them. Name each package to release with its step; an omitted package
keeps its version:

```bash
git fetch origin main --tags
go run ./cmd/connectorctl bump connectors/datadog --go minor --python minor --typescript patch
```

The package flags are `--go`, `--python`, `--typescript`, `--java`, and
`--rust`. Each takes `patch`, `minor`, or `major`. The command computes the next
version from the package's latest release tag reachable from `HEAD`,
`<directory>/<language>/vX.Y.Z`, so running it again
on the same branch changes nothing. Run it on a branch rebased onto the latest
`origin/main`; it fails when a local stable release tag of the package is not
reachable from `HEAD`. A package without a release tag gets
`v0.1.0` whatever the step. A Go package whose latest tag is an old-path tag
accepts only `--go minor`, the one-time `go/` migration step, and a Go v2 or
later release requires the major-version module path in `go/go.mod` first.
The command fails, writing nothing, when the connector does not declare the
named package, and when the proposed files would not pass `connectorctl
validate`, or when a file to edit is a symbolic link or resolves outside the
connector directory. It replaces each file through a temporary file in the
same directory, keeping the file's permissions, and if a replacement fails it
restores the files it already replaced and removes the ones it created.

It edits only the version fields and lines, keeping the rest of each file
byte for byte:

- `connector.yaml` `metadata.version` for Go and
  `spec.languages.<language>.version` for other packages;
- `python/pyproject.toml` `[project]` `version` and, in `python/uv.lock`, the
  version of the root package, the one whose source is `{ editable = "." }`
  or `{ virtual = "." }`;
- `typescript/package.json` `version` and the root `version` and
  `packages[""].version` in `typescript/package-lock.json`;
- `java/gradle.properties` `version`;
- `rust/Cargo.toml` `[package].version` and the root crate's version in
  `rust/Cargo.lock`;
- in every README of the connector, the package version pins described
  above. A version with a prerelease or build
  suffix, such as a `-rc.1` candidate tag, is not a pin, and prose such as
  "version `0.1.0`" is left for review.

It then refreshes the language packages' `dex-connector.json` files,
whose `releaseTag` names the Go version and whose `package.version` names
the package version, so `connectorctl generate --check` needs no further run.
The command prints each planned version and each file it changed.

`bump` neither adds the `(breaking)` marker nor chooses the step: a v0
breaking change still takes `minor`, and a change that breaks connections
takes `major`, also before v1.

## Connection compatibility

A connection holds a connector's authentication method, its credential, and
its settings. The minor and patch releases of a major version keep every
connection of that major version working, so an application upgrades within a
major version without authorizing again:

- every authentication method keeps its ID, its type, its credential fields
  (name, type, whether each is required, and enum values), and the scopes it
  requests: its OAuth `scopes` and `userScopes`, or the setting that `scopes`
  names with `{fromSetting}`, and the `scopes` of its `clientCredentials` or
  `serviceAccount.jwtBearer` grant from the first release that declares the
  grant;
- every authentication method keeps exactly its host-kept credentials (see
  [Host-kept credentials](manifest-authoring.md#host-kept-credentials)): none
  is added and none is removed, because a host strips them by the latest
  release's declarations and an earlier release of the major version decodes
  the shared credential without exactly those fields;
- `spec.auth.defaultMethod` stays the same, because a credential saved without
  a method uses the default method;
- the settings, `spec.configuration` and each method's `configuration`, only
  gain optional fields: none is removed, renamed, retyped, or made required,
  and no enum value is removed.

A release may add an authentication method. A single `spec.auth` method may
move to `spec.auth.methods` when the `defaultMethod` keeps its contract.
Descriptions, defaults, guides, and endpoints are not part of the connection
contract, and neither are Go names, though renaming one breaks the Go API.

Any other change to the connection contract is a new major version, also
before v1: a v0 connector that breaks its connections releases `v1.0.0`, and
the Go module path normally changes only from v2. The one-time `go/` migration
above also changes the import path without a major suffix. Other breaking
changes before v1 keep the minor bump. Adding an operation or a Trigger stays a
minor release as long
as it needs no new OAuth scope. A hosting platform that authorizes connections
with its own registered OAuth application can use a version that adds a scope
only after the provider verifies that application again for the new scope.

The rule holds from the first release of a major version. Until then, the
release candidates of that major version may still change its contract from one
candidate to the next.

`connectorctl` enforces the rule. It compares a manifest with the manifest of
the latest release of the same major version reachable from `main`, and skips
the comparison when that major version has no release yet. `connectorctl release-matrix` applies it to every
pending release, so `make catalog-check` checks a pull request and the release
workflow checks `main` before it publishes anything. `connectorctl
release-candidate` applies it to every candidate. A rejection lists each break
and names the major version the change needs.

The host-kept credentials of a method must not change within a major version
from the first release built with the rule, that is, the first release whose
source contains `schema/host_kept_credentials.go`. `connectorctl` compares them
against every such release. It does not compare them against an earlier
release, and this is not a loosening: an earlier release has no shared
credential decoding, so an application that runs it fails with "this connector
version does not support shared credentials" as soon as a broker strips any
field, whatever a later release declares. Such an application needs the newer
release, and the first release built with the rule establishes each method's
host-kept credentials.

## Dex versions

Dex Server is backward compatible with every earlier Dex SDK release, and the
platform keeps its Dex Server at the newest stable release. The repository
therefore pins no Dex Server, Dex Go SDK, or Dex CLI version:

- A module's `go.mod` records the minimum Dex Go SDK,
  `github.com/superdurable/dex/sdk-go`, that the module needs. Under minimal
  version selection an application may require any newer stable release.
- An application or coding agent may move the Dex Go SDK, the Connector SDK, a
  connector, or the Dex CLI to a newer stable release when useful, after
  reading that release's Breaking Changes section.
- Only released versions are allowed: no prerelease, pseudo-version, or
  `replace` directive.
- CI resolves the latest stable `cli-vX.Y.Z` Dex CLI release and the latest
  stable Dex Go SDK on every run. No checked-in file names a Dex version.

A library module raises its Dex Go SDK minimum only when it needs a newer
release, and then moves to the newest stable release. The exact released
Connector SDK and connector requirements in [Release order](#release-order)
and [Connector dependencies](#connector-dependencies) keep releases
reproducible; they do not cap the versions an application selects.

## Release order

Publish a language SDK first, then update a connector's dependency on its
released version in a later PR. `release-sdk-python.yml` and
`release-sdk-ts.yml` accept a semantic bump, an existing `repair_version`
tag to repair an interrupted release, and a `dry_run` input. A repair builds
from the tag, including when a newer SDK version is on `main`. The source
package version must already match the planned bump. Connector language
releases compare each language's manifest version with its own reachable tags.
The first PyPI upload needs an account-scoped `PYPI_TOKEN` repository secret.
Keep that scope while new Python packages still need their first upload; a
project-scoped token cannot create another new package. TypeScript package
manifests must not set `private: true` when releasing. Their `repository`
metadata must identify this public Git repository and the package directory
for npm provenance: `type` is `git`, `url` is
`git+https://github.com/superdurable/dex-connectors-library.git`, and
`directory` is its repository-relative package path, such as `sdkts` or
`connectors/newsapi/typescript`.

Java connectors declare the released Connector SDK version in
`gradle.properties` as `dexConnectorsSdkVersion=X.Y.Z`. Rust connectors use
`dex-connectors-sdk = "=X.Y.Z"` in `Cargo.toml` and commit `Cargo.lock`.
`connectorctl generate` writes the Java descriptor to
`java/src/main/resources/META-INF/dex-connectors/<connector directory>/dex-connector.json`
and the Rust descriptor to `rust/dex-connector.json`, relative to the connector.
The Java resource path uses the directory below `connectors/`.
Release validation requires package metadata for every declared language. A
manual candidate request fails if the language package directory is missing.
An automatic candidate dispatch may skip a missing directory and reports the
skip in its log.

The workflows build a wheel and source distribution or npm tarball, publish the archives
to PyPI or npm, then upload those same files, SHA-256 digests, and
`language-release.json` to GitHub Releases. A Python connector first release,
whose PyPI project does not exist yet, reverses that order: it ships on GitHub
first and PyPI receives the same archives later, as described below.
For Java, the trusted publisher verifies the POM coordinates, dependencies, and
SCM metadata, then signs and uploads the built runtime JAR, sources JAR, POM,
and Javadoc JAR through the Maven Central Portal. It uses
`MAVEN_CENTRAL_USERNAME`, `MAVEN_CENTRAL_PASSWORD`, and the unencrypted signing
key in `GPG_SECRET_KEY`. GitHub receives the runtime and sources JARs.
For Rust, the trusted publisher uses `CRATES_IO_TOKEN` to upload the verified
`.crate` to crates.io and attaches the same archive to GitHub.
Both include the archive digests and `language-release.json`.
`dry_run` builds and tests without creating a tag, release,
registry upload, or catalog deployment.

Language builds run with read-only repository access. A separate publish job
checks each package archive's embedded name and version against the release
plan before registry upload. The publish job regenerates digests, release
metadata, and notes using trusted tooling. On rerun, Python compares PyPI's
SHA-256 digests with local archives before replacing GitHub assets; npm accepts
an existing version only when its registry integrity matches the tarball. npm
also confirms the package name and version reported by its publish dry run.
After a PyPI upload, release jobs wait up to 120 seconds for the JSON API to
show every archive with its expected SHA-256 digest.

PyPI lets one account create only a few new projects per day, so Python first
releases are GitHub-first:

1. **GitHub release.** When a Python package's PyPI project does not exist, the
   `publish-language-github-first` job builds and tests it, creates the tag and
   GitHub release with the wheel, sdist, SHA-256 digests, and
   `language-release.json`, and uploads `language-release.complete`. It does
   not call PyPI. The release notes end with an Install section, between
   `<!-- pypi-upload-pending:start -->` and `<!-- pypi-upload-pending:end -->`,
   that gives two version-pinned installs that work at once: the release's
   wheel URL (the exact archive PyPI receives later) and a
   `git+https://...@<tag>#subdirectory=<directory>/python` source build. The
   text stays true after the PyPI upload. At most 15 such releases are created
   per run, three at a time, to bound GitHub API use. Set the
   `PYTHON_GITHUB_FIRST_RELEASE_LIMIT` repository variable or the manual
   workflow's `github_first_release_limit` input to change that cap; packages
   beyond it are deferred with `github_release_cap`.
2. **PyPI pending.** The separate `Upload Pending PyPI Releases` workflow runs
   hourly or by manual dispatch with its own concurrency group, so it cannot
   delay new GitHub/npm language releases. Every run checks every completed
   `connectors/**/python/vX.Y.Z` release in the GitHub release inventory
   against PyPI, not only the current manifest versions, so a version bump
   never abandons an earlier pending upload. Each tag's package name comes
   from the `pyproject.toml` at that tag, which must be reachable from `main`.
   A version whose wheel and sdist PyPI does not both serve joins the
   `upload-pending-pypi` queue, oldest GitHub release (by release creation
   time, then tag) first; earlier pending uploads also take new-project slots
   before newer ones. A later version of a project queued in the same run
   shares its slot. A failed PyPI or tag lookup schedules no upload and is
   reported in the plan summary with `registry_lookup_failure`. A tag counts when
   its part before `/python/vX.Y.Z` is a valid connector directory under the
   same rules as `catalog.yaml`, such as `connectors/acme/chat_api`. Scheduled
   runs consider every connector. A manual run of this workflow with
   `connector_directory` uploads only that exact directory's pending versions,
   all of them, so nested sibling connectors and the backlog cannot take its
   new-project slot.
3. **PyPI upload.** The `upload-pending-pypi` job downloads the release's
   archives, digests, and `language-release.json` from GitHub, checks every
   file against the manifest and its `.sha256` file, requires the manifest's
   `sourceSha` to equal the commit its tag points to, checks the archive
   identities, and uploads those bytes to PyPI. It never rebuilds, so a GitHub
   install and a PyPI install of one version are identical. After PyPI shows
   both archives with matching digests, the job replaces the pending Install
   block with `pip install <package>==<version>`. A failed notes edit only
   warns.

Immediately before a publish job creates or repairs any language release, it
reads the release live. A release that already has `language-release.complete`
is never modified, so rerunning an old publish job with a stale build artifact
leaves it untouched and reports `already_complete`. Otherwise the build
artifact's source commit must equal the release source and the remote tag
commit, or the job fails; rerun the whole workflow instead. Repairing an
incomplete GitHub-first release that already has archives requires those
archives to equal the rebuilt ones byte for byte, because no registry copy
exists to compare; delete the incomplete release to rebuild it. Registry-backed
repairs still replace incomplete GitHub assets with archives that match PyPI or
npm.

The pending PyPI workflow tries at most three new PyPI projects per run by default, one at
a time; uploads to existing projects are not capped. Set the
`PYPI_FIRST_PUBLISH_LIMIT` repository variable or the manual workflow's
`first_publish_limit` input on that workflow to change that cap; `0` pauses new PyPI projects
while uploads to existing projects continue. If PyPI responds
`429 Too many new projects created`, the job retries after 20, 60, and 120
seconds, then reports the upload as still pending without failing the run.
Later new-project uploads in that run defer immediately after the limit is
hit. Other upload errors fail the run, and the next run retries; uv skips
archives that PyPI already serves with the same digest. Updates to existing
PyPI projects keep the PyPI-then-GitHub order. npm first publishes keep the
serialized `publish-language-first` queue; npm documents no comparable
project-creation cap.

Each run starts at most 15 Go connector releases. Release jobs share the
repository's `GITHUB_TOKEN` budget of 1,000 REST requests per hour with CI, and
an exhausted budget fails every release in the run. One new connector's first
releases use about 35 requests: about 10 for Go (one pull-request lookup per
release-note commit, release creation with two to four asset uploads, and the
completion marker), about 13 for Python, and about 11 for TypeScript. Fifteen
new connectors therefore use about 550 requests per run. Set the
`GO_RELEASE_LIMIT` repository variable or the manual workflow's
`go_release_limit` input, from 1 to 256, to change that cap.

The plan job ranks Go versions in three tiers, each in catalog order:

1. Versions already tagged. These are recovery checks of the pushed commit, a
   targeted repair, or a manifest version whose tag exists but whose GitHub
   release, according to the run's release inventory, lacks
   `connector-release.complete`.
2. Updates of released connectors.
3. First releases.

A batch of new connectors therefore never starves an update. A tagged version
always runs. It takes a slot unless its release already has
`connector-release.complete`. The release job repairs an incomplete release
from the commit its tag points to and never changes a complete release. If a
release fails after creating its tag, every later push, hourly, or drain run
selects it again until it completes, so its language packages can publish.
The release inventory reads every release through GitHub GraphQL cursor
pagination, one point per 100 releases. The REST release list answers
HTTP 422 after 1,000 results for an unauthenticated caller, and this
repository has more releases than that. A GraphQL rate limit, which GitHub can
report as HTTP 200 with errors, waits for the reported reset within the same
20-minute budget as a REST rate limit; any other GraphQL error fails at once.
When the release inventory is unavailable, a run skips this detection, and the
next run with an inventory selects the release. Versions beyond the cap stay
untagged and are deferred with `go_release_cap`. The next push, hourly, or
drain run selects them again in the same order, so none is lost. The plan job
summary lists the selected and deferred Go tags.

`connectorctl release-matrix` lists every candidate, however many. The
selection step enforces GitHub's 256-job matrix limit on the Go matrix it
emits. Pending versions wait once the matrix is full. The plan fails only if
more than 256 tagged versions must run in one run.

A language package names its Go release in `releaseTag` and requires it.
Non-Go packages of a connector whose Go release is deferred
therefore wait as deferred with `go_release_deferred`. As a result, a run
starts at most the Go cap of npm first publishes, so they need no separate cap.
One hundred new connectors release over about seven hourly runs.

The same workflow runs hourly at minute 17 to drain pending language releases
and pending Go releases. A scheduled run repairs an incomplete language release
when its tag records the original source commit. If the upload succeeded but
tag creation failed, a later run may rebuild from newer source only when the
PyPI archive SHA-256 digests or npm tarball integrity match the published
artifacts. A mismatch fails without creating a tag. Concurrent push and
scheduled runs can cancel a queued run, so check
the release summary for remaining work; the next scheduled run selects pending
Go releases again.
The main workflow's `summarize-language` job writes published, `pypi_pending`,
deferred, and failed tags plus the pending count to its job summary and `result`
JSON output. Its `pypi_pending` tag has a new complete GitHub release whose
PyPI upload is still due, with reason `github_first_release`. The separate
pending PyPI workflow summarizes its own uploads and deferrals, including
`first_publish_cap`, `project_creation_limit`, and `registry_lookup_failure`.
A published tag with
reason `already_complete` was complete before its publish job ran. A deferred tag has no complete GitHub release yet,
with a reason such as `github_release_cap`, `go_release_deferred`,
`sdk_release_pending`, `sdk_release_incomplete`, `sdk_registry_pending`,
`sdk_release_lookup_failure`, `rust_registry_lock_pending`,
`registry_lookup_failure`, or `matrix_limit`. A failed tag with a reason such
as `sdk_requirement_invalid` was rejected before its build; see
[Pending Java and Rust SDK releases](#pending-java-and-rust-sdk-releases). To recover
manually, run `Upload Pending PyPI Releases` on `main` with the affected
`connector_directory`, or leave it empty for the whole backlog. Its plan
summary lists queued tags and deferred tags with reasons. For Go or new
language releases, use `Release Connectors and Catalog`; a manual drain also
releases pending Go versions. If a registry upload succeeded
but GitHub release creation failed, the scheduled run can repair an identical
rebuild. If the archive differs, rerun the original workflow at its source
commit as described below.

Catalog deployment still requires successful release jobs. The catalog build
reads PyPI state itself, so a pending PyPI upload cannot block deployment.
Its event gate is:

| Event | Pending Go selected | Language published | Deploy catalog |
| --- | --- | --- | --- |
| Push or manual dispatch | Any | Any | Yes |
| Schedule | No | No or summary skipped | No |
| Schedule | Yes | Any | Yes |
| Schedule | No | Yes | Yes |

The deployed catalog lists Python, TypeScript, Java, and Rust versions and capabilities
only after their GitHub release contains `language-release.complete`. While a
newer manifest language version is pending, it keeps the latest completed
version and reads that version's capability declarations from its release tag. The
catalog generator accepts a completed-tag inventory with
`--completed-language-tags`; without one, it omits language entries rather than
advertising a pending version. The local site preview, `npm run dev` in `site/`,
passes every local stable language connector tag as completed; run
`git fetch --tags` first to approximate the deployed catalog. The catalog
build also asks PyPI which listed Python releases it serves and passes those
tags with
`--pypi-published-language-tags`. Each listed Python release then carries
`pythonPackage` with its package `name`, release `tag`, and `pypiPublished`.
The directory site shows `pip install <package>==<version>` only when
`pypiPublished` is true; otherwise it shows the tag install and links the
GitHub release that holds the wheel. A failed PyPI lookup counts as pending, so
the site never shows a PyPI command that cannot install. Without the flag the
catalog omits `pythonPackage`. An idle scheduled run skips the Pages deploy.

If registry publication succeeds but GitHub tag or release creation fails,
the scheduled connector workflow retries the release and accepts only identical
registry artifacts. If the rebuild differs, rerun the failed workflow at its
original commit. If that run is unavailable, create the missing tag at the
original source commit, then dispatch the SDK workflow with `repair_version`
or `Release Connectors and Catalog` with its `connector_directory`. Rebuilding
from a newer commit can produce a different archive, which the registry
integrity check rejects.

Connector language packages require a released SDK, with
no local path, Git, file, workspace, or uv source override. CI and release
builds verify the SDK tag and GitHub release before building the connector.

A Python connector package lists `dex-connectors-sdk` exactly once, as a
version floor written without spaces: `dex-connectors-sdk>=X.Y.Z,<1`. The
floor `X.Y.Z` is the lowest released SDK the package is tested with and works
with, so an application can install several connectors that share one newer
SDK. The package's `uv.lock` must resolve the SDK at that floor; after
changing the floor, run
`uv lock --upgrade-package dex-connectors-sdk==X.Y.Z` in `python/`. The
regular locked test run therefore proves the floor, and the
[latest Python Connector SDK check](#latest-python-connector-sdk-check)
proves the newest SDK source. Validation rejects an unbounded floor, any other
upper bound or operator, a prerelease, an environment marker or extra, a floor
of `1.0.0` or later, and a second SDK requirement. Packages released before
floors keep a legacy exact pin, `dex-connectors-sdk==X.Y.Z`, which remains
valid and needs no change. A connector pull request that already edits its
Python package should move it to a floor; new packages use a floor. The SDK's
own first `1.0.0` release needs a tooling change before packages can admit it.
Local and PR language package checks accept a pending Go `releaseTag` only when
it exactly matches the connector's current `metadata.version`. The release
workflow still requires that Go tag to be reachable from `main` with
`connector-release.complete` before publishing a language package.

### Pending Java and Rust SDK releases

Java and Rust connector packages may merge before their SDK version's first
release. `make test-java-connectors` and `make test-rust-connectors` pass
`--allow-pending-sdk-release` to `validate-language-package`. That flag accepts
a missing `sdkjava/vX.Y.Z` or `sdkrust/vX.Y.Z` tag only when `X.Y.Z` is the
version the in-repository SDK releases next: the `X.Y.Z-SNAPSHOT`
`releaseVersion` default in `sdkjava/build.gradle`, or the package version in
`sdkrust/Cargo.toml`. A missing tag for any other version fails. An existing
tag keeps every check: it must be reachable from `main`, its GitHub release
must have `language-release.json`, and the registry must serve the version.
Every other package check, build, and test still runs.

With `--print-sdk-build-mode`, validation prints `registry` or
`in-repository-sdk`, and the targets build as it says. A Java package uses
`in-repository-sdk` only while its SDK release is pending; Gradle then runs
with `--include-build <repository>/sdkjava`. A Rust package follows its
`Cargo.lock`: a lockfile that records `dex-connectors-sdk` without a registry
`source`, as one written against the pending SDK does, uses
`in-repository-sdk`, and cargo runs with the `--config` value that
`component_release.py cargo-sdk-patch-config --sdk-directory sdkrust` prints,
a `patch.crates-io.dex-connectors-sdk.path` override. A pending SDK locked
from a registry fails validation. The database integration jobs choose the
Rust override from the lockfile with `component_release.py rust-sdk-build-mode`.
The committed `build.gradle`, `gradle.properties`, and `Cargo.toml` keep the
released-version form, and validation still rejects committed path, git,
workspace, or patch dependencies. After the SDK release, a pull request
regenerates the Rust lockfiles so they lock the crates.io release; until then
CI keeps building those packages against the in-repository SDK.

The release workflow never publishes against a pending SDK and always builds
Rust packages with `cargo test --locked` and `cargo package --locked` against
crates.io. Its plan job reads each Java or Rust package from the source its
build uses: the language tag when it exists, as in a repair, else the
planned commit. "In-repository SDK version" always means the planned
commit's `sdkjava` or `sdkrust`, also for a package read from an older tag,
so an SDK version that `main` moved past without releasing it is never
pending. Before any registry lookup, the plan checks each required SDK tag
once per run and holds its packages as follows. A tagged Rust repair whose
tagged `Cargo.lock` locks a path SDK is rejected first, whatever its SDK's
state, because no SDK release can change a tag's lockfile.

| State | Outcome |
| --- | --- |
| The tag does not exist and names the in-repository SDK version. | Deferred, `sdk_release_pending`. |
| The tag exists, but its GitHub release has no `language-release.json`. | Deferred, `sdk_release_incomplete`. |
| The release is complete, but Maven Central or crates.io does not serve the version. | Deferred, `sdk_registry_pending`. |
| A tag, ancestry, GitHub, or registry lookup failed after its retries. | Deferred, `sdk_release_lookup_failure`, with a warning; the run fails at the end. |
| The SDK is ready, and an untagged Rust package's `Cargo.lock` still locks a path SDK. | Deferred, `rust_registry_lock_pending`. |
| The tag does not exist and names another version, or the package or lockfile cannot be read or has the wrong TOML types, including a non-string SDK `source`, or its lockfile locks the SDK from a source other than crates.io or a path. | Rejected, `sdk_requirement_invalid`. |
| The tag exists but is not reachable from `main`. | Rejected, `sdk_release_not_on_main`. |
| A tagged Rust repair's tagged `Cargo.lock` locks a path SDK. | Rejected, `rust_tagged_path_lock`. |

A rejected package is never built. The plan logs an error in its `Build
pending or targeted repair matrix` step, and the language summary of a
non-dry run lists it as failed with its reason. The plan outputs
`rejected_count` and `sdk_lookup_failure_count`; after every publication and
the catalog deploy, the `check-rejected-language-releases` job fails the run
when either is nonzero. An SDK that is simply not ready keeps the run green,
and a later run whose lookup succeeds counts no failure.
A tag's source never changes, so `rust_tagged_path_lock` never clears by
itself: commit a `Cargo.lock` that locks the crates.io SDK and release a new
connector version. A run that starts after the SDK release and lockfile
migration selects deferred packages again, as the hourly run or a manual
`Release Connectors and Catalog` run with `drain_first_publishes` or the
connector's `connector_directory`. Neither deferral nor rejection blocks Go,
Python, or TypeScript releases or the catalog, and the build job keeps its
strict SDK validation.

Tag lookups use `git show-ref --exists`, which requires Git 2.43 or later. A
failed lookup, including an older Git, is an error, never a missing tag.
Likewise, `git merge-base --is-ancestor` exit status 1 means a tag is not
reachable from `main`; any other failure, such as a tag whose object is
missing, is a lookup error.

An SDK API change is merged and released before any connector consumes it. A
later connector pull request requires that exact published SDK version in its
`go.mod` and, when the connector should release, moves its own
`metadata.version`. The two versions are unrelated: a connector at `v0.22.0`
may require `sdkgo v0.24.0` while another connector at `v0.21.0` still
requires `sdkgo v0.21.0`. Connector modules may not use a workspace
replacement, pseudo-version, branch, or commit SHA in their checked-in
`go.mod`. The same order applies when a connector requires another connector
module; see [Connector dependencies](#connector-dependencies).

Every connector requires the same SDK module. Under minimal version selection,
an application that uses several connectors builds all of them against the
highest Connector SDK that any of them requires, so a connector can run with a
newer SDK release than the one it requires. A breaking SDK change can
therefore break an unchanged connector in that application. The
[latest Dex Go SDK check](#latest-dex-go-sdk-check) builds each connector
against the current SDK source and reports that break. Fix it by upgrading and
releasing the broken connector in its own pull request.

The `Release Connector Go SDK` workflow runs only on `main`. It verifies the
standalone module with `GOWORK=off`, finds the latest reachable SDK component
tag, calculates the requested semantic-version bump, and publishes path-scoped
release notes. The first SDK release is `sdkgo/v0.1.0` and must use the default
minor selection.

The root `catalog.yaml` file is a sorted allowlist of connector directories.
Each path starts below `connectors/` and may have any number of directory
levels. The first directory under `connectors/` is the company. Its name is
`metadata.company` with letters and digits lowercased and every other
character removed, and that directory must contain `logo.svg`. CI rejects
missing, unregistered, duplicate, unsafe, or symlinked paths, a missing
company logo, and a company that does not match its directory. It generates
the public catalog from the registered manifests. Entries declaring
`spec.languages` list Go and declared language versions; Go-only entries keep
their earlier format. Each entry lists UI units and Triggers by name and
description, and operations by name, kind, and
description, so the directory can show and search supported configuration and
actions without reading provider code. A connector with mocks also lists them
under `mocks` with the import path of its generated `mockPackage`. The workflow
publishes matching `catalog.yaml` and `catalog.json` documents. Each published
connector entry comes from its latest reachable Go tag with a GitHub release
carrying `connector-release.complete`; an unreleased manifest bump keeps the
previous released entry, and a connector without a completed Go release is
omitted. Older release manifests without directory categories use the current
catalog categories. Other language versions likewise appear only after their
language releases carry `language-release.complete`.
Each operation and Trigger also lists its supported languages for connectors
with language packages. Language release validation checks declared operations
and Triggers against generated `dex-connector.json` factories. Python and
TypeScript packages may declare Triggers. A Python package that declares a
Trigger must require `dex-connectors-sdk>=0.11.0,<1`, the first SDK release
with Trigger support; validation rejects a lower floor or a legacy exact pin.

The `Release Connectors and Catalog` workflow runs automatically after a push
to `main`. It compares every declared manifest version with reachable tags and
publishes only requested versions in parallel. A manual run accepts one
optional registered connector directory for repair; leaving it empty rebuilds
only the catalog and site. A workflow rerun includes published tags created at
the original push commit, retaining its release matrix. The workflow:

1. runs the selected connector's Current compatibility gate against the latest
   stable Dex CLI and Web;
2. verifies generated code and the standalone connector with `GOWORK=off`;
3. rejects `replace`, pseudo-version, branch, or SHA dependencies on the SDK
   or another connector, and any other module from this repository;
4. proves the exact SDK tag and every required connector tag are reachable
   from `main` and downloadable with `GOPROXY=direct` against the committed
   `go.sum`, and that each required connector release carries
   `connector-release.complete`;
5. verifies the declared version is later than the connector's latest
   release and keeps the connections of its major version;
6. includes only commits that changed that connector directory;
7. builds and tests an optional Connector Studio UI;
8. uploads `connector-release.json`, optional `connector-ui.tgz`, and digests;
9. verifies the published Go module is downloadable;
10. runs Released compatibility against the new component tag;
11. publishes the directory site, `catalog.yaml`, and `card.png` to GitHub
    Pages after a push or manual run, and after a scheduled run that selected
    Go work or published a language package. An idle scheduled run skips
    deployment. A failed Go or
    language build or release blocks the catalog publish, including Go entries.
    The site is
    `https://connectors.superdurable.io/` and the README
    preview is `card.png` beside `catalog.yaml`: a fixed-size, single-row
    badge of the site's catalog totals, rendered at 2x.

The workflow uploads `connector-release.complete` only after both publication
checks pass. A rerun repairs any release without that marker before publishing
the catalog.

CI also runs Current compatibility on pull requests and `main`. Every mode
resolves the highest stable `cli-vX.Y.Z` Dex release on GitHub, logs its tag
and commit, and verifies the downloaded CLI checksum. It lists the tags with
`git ls-remote` and reads only the chosen release from the REST API, because
every job of a run shares one API rate limit, and it skips a release whose
archive or `checksums.txt` is not uploaded yet. Connector and SDK
publishing resolve the release the same way. A daily canary runs Released
compatibility for the highest stable component tag of every current connector.
The [latest Dex Go SDK check](#latest-dex-go-sdk-check) runs on pull requests,
`main`, and the same daily schedule. A failed scheduled canary opens or updates
one `dex-compatibility` issue, and a later successful run closes it.
`DEX_CLI_VERSION` and `CONNECTOR_RELEASE_TAG` select exact releases only to
reproduce a failure.

The release artifact contains the connector ID, complete versioned manifest,
module path, release version and tag, source SHA, source manifest digest, and
optional Studio UI artifact identity and compatibility metadata.
SuperVerse Catalog consumes that artifact instead of inferring a version from
source files.

The artifact lists every authentication method under `authMethods` with its
`hostKeptCredentials`, an empty array `[]` for a method whose host keeps
nothing. `connectorctl release-artifact` fails the release build when an
entry is missing, has no `hostKeptCredentials`, or has `null` instead of an
array, so every release, candidate, and compatibility build carries the key. A
host fails closed on a release without it.

### Connector language release metadata

Every Python, TypeScript, Java, and Rust connector release, tagged
`<connector directory>/<language>/vX.Y.Z` such as
`connectors/slack/typescript/v0.5.0`, also carries `connector-release.json`
and `connector-release.json.sha256`. A connector with Connector Studio UI also
carries `connector-ui.tgz` and `connector-ui.tgz.sha256`, built from the same
source, so the `ui` entry names an asset of that release. The digest file is one
`sha256sum` line, `<hex SHA-256>  connector-release.json`. The publish job
uploads these files in the same `gh release create` or upload call as the
package archives, and writes `language-release.complete` in a later step. A
host treats a language release as usable only when `language-release.complete`
exists, and every such release built by this workflow already has
`connector-release.json`. Backfilled releases are the exception described
below.

`connectorctl release-artifact --language python|typescript|java|rust` writes the file
with `main`'s tooling from `connector.yaml` at the release source commit. It
has the Go schema with two additions and one omission:

- `language` is `python`, `typescript`, `java`, or `rust`, and `package` is
  the registry package name or Maven coordinate. Both are absent from Go releases.
- `modulePath` is omitted. A Go release always carries it.
- `version` and `tag` are the language release's, such as `v0.5.0` and
  `connectors/slack/typescript/v0.5.0`. Java and Rust releases use the same
  form with `/java/` and `/rust/` in the tag.
- `manifest`, `manifestSha256`, `sourceSha`, `ui`, and `authMethods` are
  computed as for Go releases. `manifest.spec.languages.<language>` lists the
  operations and Triggers that the package implements.

Before the file is written, the command requires several conditions:

- the manifest declares `spec.languages.<language>`;
- `version` equals that declaration's version, or is a release candidate of
  it;
- the tag is `<connector directory>/<language>/<version>`;
- any `--package` given equals the manifest's effective package name.

The golden files in `cmd/connectorctl/testdata/release-artifact/` pin Go,
Python, and TypeScript output. The build job checks the file before any
registry upload, so a manifest that `main`'s tooling rejects publishes nothing.

A `dex-app.yaml` declares a Python or TypeScript connector by package and exact
version, such as `package: "@superdurable/connector-slack"` and
`version: "0.5.0"`. A host resolves the declaration in these steps:

1. It reads `https://connectors.superdurable.io/catalog.json` and finds the
   one connector whose `languagePackages` maps a language to that package.
   `languagePackages` lists the catalog's non-Go languages with their effective
   registry package names or Maven coordinates.
2. It builds the tag `<directory>/<language>/v<version>`, adding the `v`
   prefix to the version: `connectors/slack/typescript/v0.5.0`.
3. It reads that release's `connector-release.json.sha256` and then
   `connector-release.json`, verifies the SHA-256, and checks
   `language`, `package`, `version`, and `tag`.
4. It requires `language-release.complete` on the same release.

Catalog generation, including `connectorctl catalog --check` in CI, fails
when two connector directories declare the same package name. PyPI names
compare as PEP 503 canonical names, so `dex-connector-acme-chat_api` and
`dex-connector-acme-chat-api` collide. npm names compare without case. Each
package name in the catalog therefore maps to exactly one directory.

Language releases published before this metadata existed are backfilled by the
`repair-language-connector-release` job. Scheduled runs, manual drains, and a
manual run with `connector_directory` select it; push runs skip it. The plan
selects complete connector language releases, those with
`language-release.complete`, that lack `connector-release.json` or its digest.
It excludes SDK releases and release candidates, and orders the releases
newest first by GitHub creation time. It runs `main`'s `connectorctl
release-artifact` on each tagged manifest, at most
`CONNECTOR_RELEASE_CHECK_LIMIT` tags per run, 100 by default, about 10 seconds.
Unchecked tags wait for a later run. `release-artifact` exits with code 3 only
when the manifest's content fails a schema, version, tag, package, or
`authMethods` rule. A missing or unreadable file exits with 1, and a Studio
manifest without `--ui-artifact` exits with 4, so the check retries with a
placeholder tarball. A declared language whose package metadata file is
missing exits with 5. The check decides from `git ls-tree`
whether the tag has `catalog.yaml`, `connector.yaml`, that package metadata,
and, for Studio UI, `ui/package-lock.json`, and rejects a tag that lacks one. A tag's source never changes, so
scheduled and drain runs keep only these rejected tags in an Actions cache
keyed by a hash of `go.mod`, `go.sum`, and the tooling sources. Later runs skip
those tags until the tooling changes. A Git, file system, or other
`connectorctl` failure is never cached: the plan reports the tag as
`check_failed` with a warning and checks it again next run. It starts at most
`CONNECTOR_RELEASE_REPAIR_LIMIT` repairs per run, 20 by default, three at a
time. Each repair uses about six REST requests of the shared `GITHUB_TOKEN`
budget. A targeted repair takes that directory's whole backlog. Each repair job:

1. restores the tagged source in a worktree;
2. reuses the release's `connector-ui.tgz`, or builds the UI at the tagged
   source;
3. builds the file with `main`'s `release-artifact`;
4. uploads only the missing assets, the metadata digest last, without
   `--clobber`.

An asset the release already has must equal the rebuilt one byte for byte,
or the job fails without changing the release. Rerunning a repair therefore
does nothing once the assets are present. Backfilled files arrive after
`language-release.complete`, the one exception to the upload order. A host
that sees the marker without `connector-release.json` treats the release as
not yet resolvable.

Some older releases stay without `connector-release.json`: those whose tagged
manifest `main`'s tooling rejects, for example one written before
`metadata.categories` or OAuth PKCE was required. The plan job summary lists
them as `unsupported`. Release a new patch version of such a package to make
it resolvable. The catalog still lists these releases, because language
completeness remains `language-release.complete` alone.

Language package release candidates carry the same files, built with
`main`'s tooling from the candidate commit, before their
`language-release.complete`.

### Breaking change markers

Breaking changes use the exact lowercase `(breaking)` marker in a PR title,
PR body, or direct commit message. A v0 breaking release cannot use a patch
bump. At v1 or later, a breaking release requires a major bump and the Go
module path must be migrated before publishing v2 or later.

Plain `(breaking)` marks the change breaking for every package the commit
releases: Go, Python, TypeScript, Java, and Rust. When only some language packages break,
use the scoped marker `(breaking: <language>[, <language>...])` with the
lowercase names `go`, `python`, `typescript`, `java`, and `rust`, such as
`(breaking: java)` or `(breaking: java, rust)`. The breaking rules
then apply only to the named packages; the change appears under Changes for the
others, which may release a patch. A Go package's commits include every change
in the connector directory, and a language package's commits include
changes to the shared `connector.yaml`, so a plain marker on a TypeScript-only
breaking change also blocks Go and Python patch releases. SDK releases use
their language: `sdkgo` is `go`, `sdkpython` is `python`, `sdkts` is
`typescript`, `sdkjava` is `java`, and `sdkrust` is `rust`.

A plain marker together with a scoped one, in the same pull request or in
another commit of the release, still marks every package. A change that breaks
connections affects every package, so it uses plain `(breaking)`.

Write a marker outside Markdown code. Text inside inline code spans, with any
number of backticks, and inside fenced code blocks is documentation, so a pull
request can quote a marker without marking itself. Outside code, the release
accepts only the two canonical spellings: `(breaking)` and
`(breaking: <language>[, <language>...])`, lowercase, with one space after the
colon and a comma and one space between languages. Any other parenthesized
spelling fails the release notes step instead of being ignored. Examples are a
different case such as `(Breaking: typescript)`, other spacing such as
`(breaking : typescript)`, `( breaking: typescript)`, or
`(breaking: go,python)`, an unknown or empty language such as
`(breaking: ts)`, and an unclosed `(breaking:`. Edit the pull request text or
commit message and rerun the release.

For a connector language package release, a marked commit is breaking for
that language only when it changes the language package beyond its generated
`dex-connector.json`. Descriptor-only changes appear under Changes. Package
source, other generated code, and shared-manifest-only changes still count.

## Release candidates

Language package candidates use their language tag prefixes. The packages
use `X.Y.ZrcN` on PyPI and `X.Y.Z-rc.N` on npm, Maven Central, and crates.io.
npm candidates publish with the `next` dist-tag. The workflow accepts optional `language` and
`dry_run` inputs. A dry run builds and verifies without publishing. An npm
candidate requires an existing placeholder or stable release, so it cannot
become that package's first `latest` version. Candidates use `NPM_TOKEN`
because trusted publishing is configured for the stable workflow.
Java and Rust candidates upload archives built in the read-only verification
job. The publish job signs the staged Maven files or uploads the verified
`.crate` directly. An absent `java/` or `rust/` directory skips the candidate
with a notice.

A release candidate lets an application use a connector change before review.
It publishes one connector from a commit that is not on `main` yet, tagged
`<connector directory>/go/vX.Y.Z-rc.N` for Go, where `vX.Y.Z` is the version the
commit's manifest declares and `N` counts from 1. Each new commit of the same
change takes the next `N`. A maintainer still reviews the pull request and the
release workflow publishes `vX.Y.Z` after merge.

The `Release Connector Candidate` workflow runs from `main`. A repository
dispatch of type `connector-release-candidate` with
`{"directory", "commit", "version"}`, or a manual run with the same inputs,
starts it. Because the workflow is read from `main`, a candidate commit cannot
change it. It:

1. checks the request with `connectorctl release-candidate` and `main`'s
   tooling: the commit changes only the connector's directory since it left
   `main` (a new connector also adds its `catalog.yaml` entry and, for a new
   company, its `logo.svg`); its catalog validates; the manifest declares
   `vX.Y.Z`; `vX.Y.Z` is after the connector's latest release reachable from
   `main` and keeps the connections of its major version's latest release; and
   the tag is free or already names the commit;
2. verifies the commit with a read-only token, the only job that runs the
   candidate's code: generated code, the SDK and connector dependency rules,
   `go test -race` and `go vet` with `GOWORK=off`, the Current compatibility
   gate, and an optional Connector Studio UI;
3. builds `connector-release.json` with `main`'s `connectorctl
   release-artifact`, whose version is the candidate version;
4. creates the tag and a GitHub pre-release with the release assets, or repairs
   an existing one at the same commit;
5. verifies the module downloads with `GOPROXY=direct` and uploads
   `connector-release.complete`.

A candidate never enters the public catalog, and no connector may require a
candidate: connector dependencies stay exact releases reachable from `main`.
The Released compatibility canary ignores pre-releases.

## Connectors MCP server releases

The [Connectors MCP server](../connectorsmcp/README.md) (`dex-connectors-mcp`)
links the agent tools of released connectors, so it is released by the
Release workflow itself and never by a version bump in a pull request.

**Linked connectors.** A connector is linked when its latest Go release that
is reachable from `main` and has `connector-release.complete` meets all of
these:

- its `go.mod` declares the module
  `github.com/superdurable/dex-connectors-library/<connector directory>/go`;
- it requires `sdkgo` v0.35.0 or later;
- it contains the generated `go/zz_generated_agent_tools.go`;
- its `connector.yaml` has an `agent.exposed: true` operation.

Release candidates and incomplete releases are never linked. Exposing an
operation to agents therefore reaches the server through a Go minor release of
that connector.

**Tags and versions.** Tags use `connectorsmcp/vMAJOR.MINOR.PATCH`, and GitHub
Releases are titled `Connectors MCP vX.Y.Z`; they are never marked latest.
`connectorsmcp/release.yaml` declares the release `series` as
`vMAJOR.MINOR`. Each release takes the next patch in the series, and the first
release of a new series is its `.0`. A release is cut when the linked set
(connector to version) or the `connectorsmcp/` tree on `main` differs from the
latest complete release. Tool changes are data, so they are patches. A
breaking change to the launch contract moves the series in a `(breaking)` pull
request: the minor before v1, the major from v1.

**Launch contract.** The integer `launchContract` (first `1`) is independent
of the version. It changes only when the dexcli-facing contract changes: the
flags, the ready line, `server.json`, `/healthz`, or the state directory
format. dexcli picks the highest release whose launch contract it supports.

**Release commit.** `main` keeps an empty registry. The workflow generates
`cmd/dex-connectors-mcp/zz_generated_registry.go` and a `go.mod` that requires
the exact linked connector versions, commits them on a commit whose parent is
the run's `main` commit, and pushes only its tag. `go install
github.com/superdurable/dex-connectors-library/connectorsmcp/cmd/dex-connectors-mcp@vX.Y.Z`
reproduces the build.

**Hold rule.** Each candidate set is built with `GOWORK=off`: `go mod tidy`,
a check that every connector resolves to its own version, `go vet`, a build,
a `version --output json` smoke check of the linked connectors and tools, and
`go test -race`. If the full set fails:

1. the previously released versions are built alone; if they fail, the job
   fails, because a release never drops or downgrades a linked connector;
2. each change is then added in connector ID order and kept only if the set
   still passes. A newer release that fails is held at its previous version,
   and a new connector that fails is left out. Both appear in the release
   notes and as workflow warnings.

A linked connector whose latest complete release no longer offers agent tools
also fails the job. To remove it on purpose, list its connector ID under
`withdrawnConnectors` in `connectorsmcp/release.yaml`. A withdrawal always
cuts a release, even one that links no connector, so the index stops offering
the withdrawn connector. The release commit may then equal `main`'s files.

**Assets.** Each release has, for `darwin` and `linux` on `arm64` and `amd64`:

- `dex-connectors-mcp_<version>_<os>_<arch>.tar.gz`, holding at its top level
  the regular file `dex-connectors-mcp` (mode 0755), `LICENSE`, and
  `README.md`;
- `checksums.txt` (SHA-256 of the archives and the lock);
- `connectors-mcp-release.json`, the lock: version, tag, launch contract,
  source commits, Go, sdkgo, and Dex Go SDK versions, linked connectors with
  their tools, and each archive's SHA-256;
- `connectors-mcp-release.complete`, uploaded last after the module downloads
  with `GOPROXY=direct`.

There is no Windows archive until the call-state lock supports Windows.

**Index.** The catalog job publishes
`https://connectors.superdurable.io/connectors-mcp/index.json`
(`schemaVersion: "dex-connectors-mcp/release-index/v1"`) from the releases
that have the complete marker, newest first. Each entry lists `version`,
`launchContract`, `tag`, `publishedAt`, the archive `url` and `sha256` per
platform, and the linked connectors with their tools. dexcli verifies an
archive against the index `sha256` alone, so each archive must match the
lock's SHA-256: by GitHub's asset digest, or by downloading and hashing it when
GitHub has none. The rebuild treats failures by release:

- **Newest release.** Any failure fails the rebuild. The catalog job then
  republishes the deployed index (`fell_back`), or deploys without one when
  none is deployed (`omitted`).
- **Older release, download failed.** It keeps its entry from the deployed
  index when that entry still names the same assets and SHA-256 values. It
  was verified when first published. When neither a GitHub digest nor the
  lock confirms those values in this run, the outcome is `reused_unverified`;
  dexcli still rejects a replaced archive by its SHA-256.
- **Older release, asset mismatched or deleted.** It is left out
  (`dropped_versions`), as is an older release whose download failed and that
  has no matching deployed entry.

The index never blocks the catalog. After the catalog deploys, the
`check-connectors-mcp-index` job fails when the outcome is `fell_back`,
`omitted`, `dropped_versions`, `reused_unverified`, or `empty` (no release
listed although a complete one exists), so a degraded index shows as a red
Release run. An empty index is `ok` only before the first release. To repair it:

1. Read the job's warnings in `build-catalog` for the release and the reason.
2. For a transient download failure, rerun the Release workflow manually with
   no inputs. That rebuilds only the catalog and the index.
3. For a corrupted or missing archive or lock of the newest release, delete
   its `connectors-mcp-release.complete` asset. The next run finds the
   incomplete tag, rebuilds that release from its tag, uploads its assets
   again, and marks it complete.
4. For an older release with a mismatched or deleted archive, either upload
   the original archive again (its SHA-256 is in the lock and
   `checksums.txt`), or delete that release's
   `connectors-mcp-release.complete` asset to retire the version from the
   index on purpose. Then rerun the Release workflow.

**Failures and repair.** The job runs after the Go release shards in every
Release run, including runs that released nothing, so `GO_RELEASE_LIMIT`
deferrals need no handling. Its failure never blocks connector releases or the
catalog. When a pushed tag's release lacks the complete marker, the next run
rebuilds that tag's release before it plans a new one. A `dry_run` builds,
packages, and uploads the archives as a workflow artifact without pushing a
tag or creating a release. CI runs `make test-connectors-mcp` with Go 1.25 for
changes under `connectorsmcp/` or `sdkgo/`, against this commit's `sdkgo`.

## npm token rotation

The first npm upload needs the `@superdurable` organization and a `NPM_TOKEN`
that can create public packages in that scope. If publish requires 2FA, the
token must be allowed to bypass it. CI cannot verify the organization's
settings or token permissions before the real upload.

CI uses npm trusted publishing through GitHub OIDC for packages with a trusted
publisher configured. The first release of a new package uses the repository's
granular `NPM_TOKEN`, with read/write access to `@superdurable`. An existing
package uses the token only when its trusted publisher rejects the workflow.
The token has a 90-day maximum lifetime. The weekly `Check npm publishing
token` workflow runs `npm whoami` and reads repository variable
`NPM_TOKEN_EXPIRES_AT` first. If absent, it matches the current token prefix
in `npm token list`. Unknown expiry produces a warning and a rotation issue.
It fails within 14 days of known expiry or when the token is invalid, and opens or comments on a deduplicated issue mentioning
`@longquanzheng`. npm authentication failures during release do the same.

To rotate the token, create a new granular npm token with read/write access to
the `@superdurable` scope using the owner's account and 2FA. Replace the
repository Actions secret `NPM_TOKEN` and set repository Actions variable
`NPM_TOKEN_EXPIRES_AT` to the new token's ISO expiry date (`YYYY-MM-DD`), then run the `Check npm publishing
token` workflow manually. Do not print or commit the token. After a package's
first publish, the owner may run
`script/npm-configure-trusted-publishers.sh` locally to preview missing
trusted publishers, then add `--apply` with npm account 2FA to configure them.
The script covers this repository's connector packages and TypeScript SDK.

## Latest Dex Go SDK check

`make test-dex-compat-latest-go-sdk` checks that the Connector SDK and the
selected connectors build with the latest stable Dex Go SDK. It resolves that
version once with `go list -m github.com/superdurable/dex/sdk-go@latest`, then
copies `sdkgo` and each connector to a temporary directory. Each connector copy
replaces its released Connector SDK with the copied `sdkgo` source, as an
application does when it moves every library to its newest release. In every
copy the check runs:

1. `go get github.com/superdurable/dex/sdk-go@<latest>` and `go mod tidy`;
2. `go build ./...`;
3. `go vet ./...` with no build tags and with each of `integration` and
   `live`, so tagged test files compile too;
4. for a module whose `//go:build` lines name an operating system, such as
   the Connector SDK's file-lock sources, `go vet ./...` with no build tags
   and `GOOS` set to each of `linux`, `darwin` and `windows`, so every
   platform's files compile too.

The check only compiles code. It needs no Dex Server or provider credentials
and never edits the checkout. CI runs it for affected connectors on pull
requests and pushes to `main`, and for every connector on the daily schedule.
A failure names each module that does not build or vet with that Dex Go SDK.

## Latest Python Connector SDK check

`make test-python-connectors-latest-sdk` tests every selected Python connector
package that declares an SDK floor against the current `sdkpython/` source. It
builds one SDK wheel from `sdkpython/`, then for each package:

1. runs `uv sync --locked` into a temporary environment, leaving the package's
   `.venv` on its locked floor;
2. replaces the locked SDK with the built wheel and confirms the installed
   version matches `sdkpython/pyproject.toml`;
3. runs `mypy --strict` on `src/` and `pytest` on `tests/`, including the
   conformance replay.

Packages with a legacy exact pin claim no newer SDK release and are skipped,
as are all packages when the SDK source is `1.0.0` or later. The CI job
`python-connectors-latest-sdk` checks affected connectors on pull requests and
pushes to `main`. A change under `sdkpython/`, the daily schedule, and manual
runs check every package, because an SDK change is what can break an unchanged
connector. The `<1` bound promises that every `0.x` SDK release works with
each floor package, so an `sdkpython` change must keep this check passing. A
connector failure on a connector pull request is fixed in that pull request.

## Connector dependencies

A connector module may require another connector module, for example a
connector that routes each request to one provider connector's Query. Every
`github.com/superdurable/dex-connectors-library/connectors/...` requirement in
a connector's `go.mod`, direct or `// indirect`, must:

- be an exact stable version such as `v0.7.0`, never a `replace`,
  pseudo-version, prerelease, branch, or commit SHA;
- have its tag, such as `connectors/openai/go/v0.7.0`, reachable from `main`;
- have a GitHub release that carries `connector-release.complete`, so a
  release that failed before its final check does not count;
- download with `GOWORK=off GOPROXY=direct`.

The SDK requirement also needs a reachable tag and a direct download. No other
module from this repository may be required at any version: not the root tooling
module, another SDK major path such as `sdkgo/v2`, or an `examples/` module.

The check runs each download inside the connector module, so Go verifies it
against the committed `go.sum`. The check never edits `go.sum`. When a
download would add an entry, the check restores the file and fails. Run
`go mod tidy` in the connector and commit the result.

`make test-connectors` runs this check for each affected connector on pull
requests and pushes to `main`, and for every connector on the scheduled run.
The release job runs it again before publishing. Release the dependency first:
merge its PR, wait for `connector-release.complete`, then require that exact tag in a later PR
for the dependent connector. Until then, the dependent PR fails CI. This also
keeps one released module per PR.

Go uses minimal version selection, so each requirement is a minimum. An
application that requires `connectors/openai v0.8.0` directly and a connector
that requires `v0.7.0` builds both against `v0.8.0`. The dependent connector
therefore runs code it was not released with. A v0 minor may break its build or
change a default it relies on. Batch dependency upgrades into planned releases
of the dependent connector instead of releasing it after every dependency
release. Upgrade immediately for a security fix.

CI also runs an advisory job for every connector that requires another
connector. It generates `go.work` with `make workspace` and runs `go vet ./...`
and `go test ./...` in workspace mode, so the dependent builds against the
current source of its dependencies.
A failure warns a dependency PR that it breaks a dependent. It does not block
merge, because that PR cannot change the dependent under the
one-released-module rule.

## Local verification

Run the SDK as a standalone consumer would:

```bash
cd sdkgo
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
```

Run each connector the same way:

```bash
cd connectors/openai/go
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
```

Validate the catalog source after adding, moving, or deleting a connector:

```bash
go run ./cmd/connectorctl catalog --check --catalog catalog.yaml
```

Generate the public catalog locally:

```bash
go run ./cmd/connectorctl catalog --catalog catalog.yaml --output dist/pages/catalog.yaml
```

Release planning is covered by temporary-repository tests:

```bash
python3 -m unittest script/release/component_release_test.py
```

Validate one connector's SDK and connector dependencies as CI does:

```bash
git fetch origin main --tags
python3 script/release/component_release.py validate-connector \
  --component-path connectors/openai \
  --sdk-module github.com/superdurable/dex-connectors-library/sdkgo
```

The check reads GitHub releases through an authenticated `gh` and compares
tags with `origin/main`. Pass `--main-ref` to compare with another ref. It
never edits the connector's `go.sum`.

Run the compatibility modes locally. Each uses the latest stable Dex release;
set `DEX_CLI_VERSION`, such as `cli-v1.4.2`, only to reproduce a failure:

```bash
make test-dex-compat-current
make test-dex-compat-released
make test-dex-compat-latest-go-sdk
```
