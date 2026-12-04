# Dex Connectors Library — Codex Instructions

Open-source Dex-native connector SDKs, provider connectors, manifests, code
generation, React primitives, directory UI, and examples.

After a contributor enters this checkout, this file, `docs/`, and the owning
module README are the sole connector-authoring authority. The installed Dex
Connector Contributor skill may locate and bootstrap the repository, but it
does not own implementation, acceptance, or release rules.

## Plan Mode

Every implementation plan includes Tests, Documentation, and UI/UX. Use
`N/A: <one-line reason>` only when a section genuinely does not apply.

### Tests

- List specific scenarios and why each needs unit, integration, or E2E coverage.
- Prefer real Dex integration tests for Step, retry, Trigger delivery, Stream,
  Attribute, RPC, and transition behavior.
- Do not add a unit test when the behavior is only meaningful across a real Dex
  Worker, Client, persistence, or retry boundary.

### Documentation

- Update the owning module README or `docs/` contract page when public behavior
  or authoring guidance changes.
- Application snippets must come from runnable files under `examples/` or a
  connector's `examples/` tree. Never invent an API for documentation.

### UI/UX

- State whether React primitives, Connector Studio UI, or the directory site is
  affected. Do not invent UI work for changes without a visible surface.

## Repository Boundaries

- Keep the Go SDK in `sdkgo` and every connector's Go module in `connectors/<dir>/go/`.
- Keep `connector.yaml`, `README.md`, company `logo.svg`, `ui/`, and the `python/`, `typescript/`, `java/`, and `rust/` packages outside `go/`.
- Keep language SDKs in `sdkpython/`, `sdkts/`, `sdkjava/`, and `sdkrust/`, and connector packages in their `python/`, `typescript/`, `java/`, and `rust/` directories.
- Group one company's connectors below one directory. The first directory under
  `connectors/` is the company, must match `metadata.company`, and must contain
  `logo.svg`.
- Provider operation calls made for a Flow belong in Dex Step `Execute`; RPC
  handlers must not call providers. Trigger sources may poll or subscribe to
  provider events before routing them to a Flow, and setup UI provider commands
  may perform their declared read-only setup operations.
- Preserve stable Flow, Step, Attribute, Stream, connector, operation, branch,
  Trigger, binding, and RPC identities.
- Register every Attribute and Stream in the consuming Flow persistence schema.
- Keep secrets out of Flow input, Attributes, Results, receipts, Streams, logs,
  generated values, UI artifacts, catalogs, and release artifacts.

## Connector Authoring

- `connector.yaml` is the source for company, directory categories, release
  version, generated Config, Credentials, definitions, branch fields,
  operation-specific Step factories, Trigger factories, UI metadata, and defaults.
- `metadata.categories` lists one or two IDs from the fixed taxonomy in
  `schema/connector_categories.go`; the first is the primary category. See
  [manifest authoring](docs/manifest-authoring.md#directory-categories).
- Normal application APIs use operation-specific factories such as
  `openai.NewCreateResponseStep`. Generic `sdkgo.NewQueryStep` and
  `sdkgo.NewMutationStep` are advanced escape hatches.
- Every connector has `go/go.mod`, README, manifest, generated code under `go/`, and
  provider tests.
- Every connector has at least one runnable Flow under `go/examples/` with a
  Worker entrypoint, strict FDG 2.0 generation instructions, deterministic
  tests, and the connector's static `ConnectionName`.
- Register every connector directory in the sorted root `catalog.yaml` list.
  Paths may have any depth below `connectors/`.
- The catalog is the only shared file changed when adding a connector. Add,
  move, or remove an entry only when its directory changes; version-only
  changes do not modify it.
- Never edit generated connector code. Change the manifest or generator and run
  the generation check.
- Before changing authorization, operation, Trigger, example, or UI
  configuration, read [configuration guidance](docs/configuration-guidance.md)
  and audit every field visible in Dex Web Connections for every affected
  runnable example.

### Connector-local example and live verification

- Every new connector or user-visible capability includes a checked-in runnable
  example. A behavioral fix extends the smallest example that proves the fix.
  Documentation-only, generated-only, or internal refactors may rely on an
  existing example only when it still covers the unchanged public path and the
  pull request records why no example change was needed.
- Treat that example as the minimal consuming application and primary end-to-end
  verification path. Run it against a real Dex stack, not only a fake provider
  or headless routing check.
- When safe provider authorization is available, exercise the same example
  against the real provider through the user-controlled Dex Web Connections or
  OAuth flow. Never ask for pasted tokens or browser credentials. Otherwise
  name the exact unverified live behavior and do not claim live or end-to-end
  verification.

### Connector Configuration UX

- Audit the authorization form and every operation and Trigger
  `ConfigurationUI` unit exposed by every runnable example. Every visible
  field has connector-owned guidance; a label or generic type description is
  insufficient.
- Keep provider constants and safe operational defaults in `connector.yaml`.
  Do not make users transcribe endpoints, limits, scopes, or other fixed values.
- Dex Web displays each manifest default below its field as parenthetical
  guidance. Describe its units, valid format, and when an override is useful;
  do not duplicate the literal default in prose.
- Derive identity and resource fields from verified OAuth/OIDC claims or
  declared read-only setup commands whenever the provider can supply them.
  Do not replace derivation with explanatory copy or duplicate free-text input.
- Every credentialed connector declares an authorization guide. For every
  remaining user-supplied field in authorization, operation, or Trigger UI,
  state the provider URL to start from, the exact page path, how to create,
  select, or find the value, its expected format and units, whether it is
  secret, and what blank means.
- OAuth/OIDC setup identifies the provider application page, redirect URI,
  enabled APIs, scopes, and consent requirements before starting authorization.
- `ConnectorUIUnit.Description` is required and explains the choice in the
  context of that operation or Trigger, including provider-derived picker
  output and blank behavior.
- Configuration UI tests enumerate visible fields and cover instructional
  links, derived outputs, parenthesized defaults, validation, and secret-safe
  rendering.

### Optional OAuth/OIDC Authorization Evidence

- This evidence applies only when adding a connector or operation whose manifest
  sets `spec.auth.type: oauth2`, including OAuth 2.0 and OpenID Connect.
- Open the pull request before requesting live authorization testing or evidence.
  Evidence is recommended, never a prerequisite for opening or early review.
- After opening the pull request, remind the author to test the real provider
  application, API, or scope configuration. They may attach a screenshot to the
  pull request description showing the provider and enabled APIs or scopes.
- API keys, manually entered tokens, webhook secrets, and other static
  credentials do not need this recommendation.
- Redact tokens, client secrets, account details, and unrelated personal data.
  Do not commit authorization screenshots to the repository.
- If live authorization testing is incomplete, say so plainly. Never fabricate
  authorization evidence or claim unperformed setup.
- Reviewers treat the evidence as advisory and do not block early connector
  sharing solely because it is absent.

## Dex Semantics and Skill Routing

- Before changing Connector Step options, branches, retry, durability, Trigger
  delivery, Flow examples, or other Dex semantics, load the installed `dex-sdk`
  skill through the host's native skill mechanism and follow its Core and Go
  guidance. This repository owns the connector-specific rules.
- If the skill is unavailable, stop the Dex application-modeling portion and
  follow https://docs.superdurable.io/build-with-ai/dex-developer-skill.
- A connector manifest author marks every branch that is not a happy path
  `optional: true`. Only the happy-path branch is required; every other branch
  is optional.
- Applications and examples wire only happy-path branches by default; an
  unwired optional branch fails the Flow when selected. Wire another branch
  only to show a required business reaction, and put a comment at that wiring
  naming the reaction.
- A connector selects a branch only for a definite outcome and never repeats
  it: invalid input or configuration found before dispatch, HTTP 400, 401, 403,
  404, 411, 413, 414, 415, or 422 whose body shows no acceptance, or a
  documented provider business error code. Every other outcome after dispatch
  is unknown, such as a timeout, a lost connection, any 5xx, 408, 409, any other
  4xx, or an unparseable, oversized, or contradictory response. It repeats as
  the operation's `execution.repeatOnUnknown` tier allows, until the retry
  budget runs out, when the Flow fails. A transport failure before the request
  left the process, 429, 503, and a Fence `FailClosed` decision return Retry;
  exhausted retries never become uncertainty. After a possible earlier send,
  select only the happy path or `uncertain`, never `defect`,
  `providerRejected`, or another refusal. On a definite refusal of a first
  send, record `canResend` on the Fence before selecting the branch. The tiers:
  - `safe`: a read, an idempotency key, an absolute replacement, upsert, or
    delete, or a harmless repeat. Retry within the Step retry policy. Every Query
    is `safe`. A safe Mutation's factory keeps `MaxSends` for compatibility and
    ignores it.
  - `limited`: not idempotent, but a duplicate is acceptable, such as an email,
    a chat message, a ticket, an SMS, or a billed LLM call. Read back first when
    possible, then resend while possible sends stay below `execution.maxSends`
    (2 to 10, default 3), passing `call.MaxSends()` to the single-dispatch
    Fence. Select `uncertain` only when the cap is reached and read-back cannot
    confirm the write. A Mutation that omits the tier is `limited` with
    `maxSends: 3`, or `safe` when `agent.retry` is `safe`.
  - `unsafe`: a duplicate does real, hard-to-undo harm. Use it almost never:
    adding one requires a GitHub issue that mentions @longquanzheng and explains
    why. Read back only and never resend; an unconfirmed write selects
    `uncertain`.
- One Step may make several fenced writes, each with its own Call ID; it makes
  them in a deterministic order, because a repeated operation's Call ID depends
  on its position in the attempt. Hosts such as Dex Agents and the Connectors
  MCP server classify results by branch and never parse Fence markers.
- When an operation's repeat safety depends on application-supplied content,
  such as SQL `execute` or a generic HTTP `sendRequest`, the generic operation
  is `safe`, and a separate `*NonIdempotent` operation, such as
  `executeNonIdempotent` or `postNonIdempotent`, is `unsafe`. The application
  chooses which to use.
- Omitted manifest `execution.retry` uses one-second initial delay, coefficient
  2, five-minute maximum interval, unlimited attempts, and one-hour total
  duration. A policy with limited attempts or under one hour requires a sentence
  explaining `billedOperation`, `personWaiting`, or `duplicateWriteRisk`;
  applications override per Step with
  `StepOptionsOverride.ExecuteRetry`, and override one `limited` Step's send cap
  with the factory's `MaxSends` (1 to 10), which also widens limited attempts.
- Execute durability defaults to async. Use sync only when the operation is very
  likely to exceed seven seconds. An LLM generation call may use sync. Do not
  choose sync merely because the Execute timeout ceiling is 30 seconds.
- Every Step type in a Flow Definition Graph 2.0 source declares exactly one
  `// dex:explanation text:"..."` directive beside its `dex:group`.
- Application RPC handler and explicit RPC names begin with concrete verbs such
  as `get`, `list`, `describe`, `send`, `update`, `delete`, or `move`.
- Python examples do not use `del` merely to mark required callback parameters
  or local values as unused.

## Versioning and Release Order

- Each connector is versioned and released on its own. Its manifest
  `metadata.version` is the release source of truth and is independent of
  other connectors and of the SDK version. Leaving it unchanged explicitly
  defers release.
- `spec.languages.<language>.version` for `python`, `typescript`, `java`, and `rust` releases that package independently of Go and the others. Its metadata (`pyproject.toml`, `package.json`, `java/gradle.properties`, or `rust/Cargo.toml`) must match the manifest.
- A language package lists exactly the operations and Triggers it implements in `spec.languages.<language>`; the catalog and site show per-capability language support.
- Every Python, TypeScript, Java, and Rust connector package must replay Go-verified provider
  scenarios from `conformance/connectors/<directory>/scenarios.json`. Cover each
  Go-tested operation branch, Retry, uncertainty, request count, and provider
  idempotency-key behavior. CI requires fixtures for every language
  package on every event and scope, unless `conformance/exemptions.yaml` exempts
  its connector.
  Porters write scenario inputs, prior state, and provider responses; Go record
  mode writes complete requests, exact outputs, production idempotency keys,
  and retry decisions. CI verifies a nonzero value for every input field, each
  declared branch, separate final-attempt 429 and 5xx Retry scenarios and a
  transport failure per operation, uncertainty when a non-safe operation
  declares it, SDK-encoded exact outputs, and exact Go recordings. A safe
  Mutation may leave `uncertain` and `invalidResponse` unreplayed. The runners
  present a recorded heartbeat in the installed SDK's checkpoint format.
  Pending scenarios are rejected; other recovery paths remain a review
  requirement.
- The reviewed `conformance/exemptions.yaml` exempts only `connectors/postgresql`,
  `connectors/mysql`, `connectors/mongodb`, `connectors/microsoft/sql-server`, and
  `connectors/superdurable/email`: their native wire protocols cannot be recorded
  by the HTTP replay runner. Adding an exemption requires a tooling PR. For each
  exempt non-Go package, replace replay with unit tests for every
  Go-tested branch, retry, uncertain decision, and protocol-error classification,
  plus real protocol integration tests in CI service containers. Database ports
  use Go connector live-test scenarios and connection variables when available.
  MongoDB ports use the CI `mongo:7.0` service through `MONGODB_CONNECTOR_TEST_URI`.
  Email ports mirror the Go connector's in-process `internal/mailtest` tests,
  including `send_message_test.go` and `search_messages_test.go`; their CI
  integration tests use the `EMAIL_CONNECTOR_TEST_*` GreenMail variables.
  GreenMail lacks STARTTLS, so protocol unit fakes cover that path.
  Developers do not run Docker locally. Python integration tests live in
  `python/tests/integration/` and TypeScript integration tests in
  `typescript/test/integration.test.ts`.

- A connector PR that should release moves only that connector's version one
  step from its latest tag: patch for a fix, minor for an addition such as an
  operation or mocks, and for a breaking change `(breaking)` with a minor bump
  before v1 or a major bump from v1. A change that breaks connections, as
  `docs/versioning-and-releases.md` defines, is a major bump also before v1:
  v0 releases `v1.0.0`. First releases use `v0.1.0`. Tooling accepts a skipped
  step or another first version, so review checks both.
- Core SDK tags use `sdkgo/vX.Y.Z`. Connector tags use the module directory,
  such as `connectors/openai/go/vX.Y.Z`.
- For the one-time Go module move, use exactly one minor bump after the latest
  reachable old-path Go release, including v1 connectors such as Slack. The new
  import path forces opt-in; old tags remain history and receive no new releases.
- Language SDK tags use `sdkpython/vX.Y.Z`, `sdkts/vX.Y.Z`, `sdkjava/vX.Y.Z`, and `sdkrust/vX.Y.Z`. Connector language tags append `/<language>/vX.Y.Z` to the connector directory.
- Java packages publish to Maven Central as `io.superdurable:dex-connector-<slug>` and Rust packages to crates.io as `dex-connector-<slug>`; `<slug>` is the connector directory below `connectors/` with `/` replaced by `-`.
- The Release workflow alone releases the Connectors MCP server: it tags `connectorsmcp/vX.Y.Z` on a release commit off `main` when the linked connector set or `connectorsmcp/` changes. `connectorsmcp/release.yaml` sets the series and lists withdrawn connectors.
- Release each language SDK before connectors that require it. New npm packages
  use the scoped CI token for first publish, and existing packages use trusted
  publishing when configured. First PyPI uploads use the account-scoped
  `PYPI_TOKEN`. The trusted publisher uploads Java packages through the Maven
  Central Portal with `MAVEN_CENTRAL_USERNAME`, `MAVEN_CENTRAL_PASSWORD`, and
  `GPG_SECRET_KEY` for signing. It publishes Rust crates to crates.io with
  `CRATES_IO_TOKEN`.
- Connector modules require an exact published Connector Go SDK release.
- Dex Server is backward compatible with every earlier Dex SDK release. Pin no
  Dex Server, Dex Go SDK, or Dex CLI version; record minimums instead. A
  module's `go.mod` records a minimum `github.com/superdurable/dex/sdk-go`
  release. Raise it only when the module needs a newer release, then to the
  newest stable release, after reading that release's Breaking Changes section.
- Use only released Dex versions: no prerelease, pseudo-version, or `replace`.
- CI resolves the latest stable Dex CLI and Dex Go SDK on every run. Set
  `DEX_CLI_VERSION` only to reproduce a failure.
- A connector may require another connector module only at an exact released
  tag that is reachable from `main` and whose GitHub release has
  `connector-release.complete`. Release the dependency first and pin it in a
  later PR.
- From this repository, connector modules may require only the SDK and other
  connector modules, never the root module or an `examples/` module.
- Connector `go.mod` files must not contain `replace`, pseudo-versions, branches,
  or commit SHAs.
- If a connector needs an SDK change, release the SDK first. Upgrade connectors
  in later PRs only after that SDK tag exists. Exception: a Java or Rust package
  may require the in-repository SDK version before its first release; CI builds
  it against that SDK source, and the release defers it with
  `sdk_release_pending` until the tag exists.
- During discovery, use the ignored `go.work` from `make workspace` or a
  temporary local `replace` and run full connector verification. Never commit
  that `replace`.
- Test every module with `GOWORK=off` before release.
- Connector releases run automatically after merge to `main`; manual runs only
  repair incomplete releases or catalog deployment.
- A Go release candidate `<connector directory>/go/vX.Y.Z-rc.N` publishes one
  connector from a commit that is not on `main` through the `Release Connector
  Candidate` workflow. The commit changes only that connector's directory (a new
  connector also its catalog entry and company logo), and `vX.Y.Z` is its
  manifest version, after its latest release. A candidate is a GitHub
  pre-release with the release assets, never a release, a public catalog entry
  or a connector dependency.
- A v0 breaking release cannot be a patch. A v1+ breaking release requires a
  major-version module-path migration.

## PR, Commit, and Branch Rules

- Use one released module per PR unless a repository-wide mechanical change
  requires several. A connector batch port PR may contain 5-8 connectors of one
  language when every package is a first `v0.1.0` release and passes conformance.
  The coordinator merges one batch at a time and confirms its Release run
  created every package's GitHub release, and published each new npm project,
  before merging the next batch. Python first uploads to PyPI may lag behind
  their GitHub releases because PyPI limits new-project creation rates. Each
  Release run starts at most `GO_RELEASE_LIMIT` (default 15) Go connector
  releases and defers the rest, with their language packages, to later runs.
- Use `sdkgo:`, `sdkpython:`, `sdkts:`, `sdkjava:`, `sdkrust:`,
  `connector(<slug>):`, `connectors(python):`, `connectors(typescript):`,
  `connectors(java):`, `connectors(rust):`, `tooling:`, or `docs:` subjects.
- Put the exact lowercase token `(breaking)` in the PR title or body and final
  commit message for every public breaking change. When only some language
  packages break, scope it as `(breaking: <language>[, <language>...])` with
  `go`, `python`, `typescript`, `java`, or `rust`; only the named packages then
  need a breaking bump. Plain `(breaking)` applies to every package, and a change
  that breaks connections uses it. Markers inside Markdown code are ignored;
  any other spelling outside code fails the release.
- Fetch and branch from the latest `origin/main`. See
  `.cursor/rules/git-branch.mdc`.
- End every changing agent turn with one commit and a clean working tree. Do not
  create empty commits for discussion-only turns.
- Preserve unrelated user files and changes.
- Never add an AI tool as Author, Committer, or `Co-authored-by`. Never use
  `--no-verify`. Verify the final message with `git log -1 --format=%B`.

## Agent Rule Synchronization

Keep Cursor (`.cursor/rules/`), Codex (`AGENTS.md` and `.codex/rules/`), and
Claude (`CLAUDE.md`) rules equivalent. Update all affected mirrors in one
commit.

## Code Quality

### Naming and API Shape

- Prefer complete, precise domain names for APIs, interfaces, classes, types,
  methods, functions, fields, variables, and constants. Brevity is not a goal.
- Avoid generic names such as `Get`, `Update`, `Manager`, `Data`, or `Handler`
  when a domain-specific name is available at the call site.
- Boolean variables, internal fields, and boolean-returning helpers use clear
  predicates such as `isXxx`, `hasXxx`, `canXxx`, `shouldXxx`, or
  `supportsXxx`. Stable public and wire names remain unchanged.
- Do not introduce `NormalizeXyz`. Name the operation precisely, such as
  `TrimWhitespace`, `CanonicalizeURL`, or `ValidateAndSortSelections`.
- Do not use vague names such as `normalize`, `normalizer`, or `runtime` for
  packages, directories, files, classes, structs, interfaces, fields,
  parameters, variables, or helpers. Name the exact domain behavior, owned
  state, or responsibility.
- Reuse existing repository and public API terms instead of inventing synonyms.
- Variables, including fields and parameters, use descriptive names. Go method
  receivers and `i j k n err ctx ok t mu wg id r w ch` are allowed exceptions.
- Design public APIs so call sites read naturally in their host language.

### Construction and Structure

- Use constructor injection. Never add setter, `Inject*`, `Wire*`, or exported
  mutable-field injection after construction.
- Pass a pointer to the component's config section instead of individual
  tunables or an unrelated root config object. Fail fast on a required nil
  dependency.
- Lift a closure into an explicit struct method when it captures three or more
  values, mutates captured state, has multiple call sites, or outlives one
  statement. One-shot callbacks and tiny pure transforms are fine.
- Keep a struct's methods in one primary file.
- In Go files, callers precede callees: types and constructors first, then the
  main entry path, handlers, mutators, converters, and leaf helpers.
- Use a package's declared name. Alias imports only for a collision, ambiguity,
  or an established repository convention.
- Required dependencies fail fast. Check nil only when nil is an expected state.

### Comments and Public API Documentation

- New comments explain only a non-obvious reason, trade-off, invariant, or
  external constraint. Prefer a precise name over an obvious comment.
- Keep each new contiguous comment block under 20 words unless the user asks for
  detail. Return-value documentation and public SDK/API documentation are
  exempt.
- Preserve existing comments verbatim during refactors. Move them with their
  code. If behavior makes one stale, change only the outdated references.
- Document every hand-written public SDK and connector type, interface, method,
  function, constructor, field, constant, enum value, and equivalent construct.
  Do not add documentation to generated or non-public declarations.
- Public API docs start with a summary and explain relevant defaults, units,
  lifecycle, concurrency, ownership, side effects, errors, and limitations.
  Give a complete Go example for each related API family in package docs,
  READMEs, or runnable examples.

### Errors, Ownership, and Files

- Handle every returned error by returning, logging, or explicitly acting on it.
  A deliberately ignored best-effort error needs a short reason.
- Treat provider/client input and persisted external files as untrusted: validate
  and return an error. Trusted internal invariants may use a named `Must*`
  helper or fail fast.
- Do not deep-copy messages defensively. Copy only when an algorithm needs an
  independently mutable value or a public API promises isolation.
- Before producing a binary, add its exact output path to `.gitignore` and
  remove stray uncommitted binaries.
- Every new or edited hand-written Go, Python, TypeScript, TSX, CSS, and HTML
  source starts with the repository MIT SPDX header. Skip generated files.

## Go Connector SDK Conventions (`sdkgo/`)

- Factory and constructor names include the domain noun when package context is
  insufficient.
- Identity types use `*ID`, not `*Ref`, unless the value is specifically a
  logical reference such as `ConnectionRef` or `OperationRef`.
- Optional fields use pointers when zero is a meaningful distinct value.
- Names describe the actual semantic action.
- Keep public APIs thin and omit parameters the SDK can derive safely.
- Do not wrap a few flat inputs in an options struct. Use options for a coherent
  extensible configuration surface.
- Functional options use sealed apply methods, never marker interfaces plus a
  type switch.
- Schema-erasure interfaces are sealed with unexported methods; application
  names remain on typed values.
- When an entry method needs a recursive or stateful helper, use a precise
  `doXxx` or domain-specific name and keep the entry method thin.

## Tests

- Run `dexcli visualize` with `--open=false` for local verification unless
  the requested verification requires its browser UI.
- Run Go suites and vet through the repository Makefile. Test every standalone
  module with `GOWORK=off`.
- Use a real Dex integration test for behavior crossing a Worker, Client,
  persistence, wait, retry, Trigger, RPC, Attribute, or Stream boundary.
- Use unique Flow IDs and convergence polling. Never use a fixed sleep to guess
  when asynchronous state has converged.
- When an agent starts `dexcli dev` or `dexcli web`, it passes `-open=false`, so
  no browser opens on the owner's desktop, and stops it when done.
- A fixed wait is allowed inside the system under test or when elapsed time is
  itself the behavior being verified.
- Never skip, gate, or early-return around a failing assertion merely to green
  the suite. Diagnose the root cause and fix product behavior or expectations.
- Keep provider fakes credential-safe and assert retry, duplicate, terminal,
  recovery, and unknown-outcome behavior where relevant.
