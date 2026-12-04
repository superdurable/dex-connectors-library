# Connector manifest and code generation

Each connector module owns `connector.yaml`. Its `metadata.company`,
`metadata.categories`, and `metadata.version` fields feed the public Connector
catalog and declarative release workflow; see
[Directory categories](#directory-categories). A version change requests a release of that connector only
after merge; leaving it unchanged explicitly defers release. See
[Choosing a connector version](versioning-and-releases.md#choosing-a-connector-version).

Optional `spec.languages` entries for `python`, `typescript`, `java`, and
`rust` each require a stable `vX.Y.Z` version and explicit `operations` and
`triggers` lists. An optional `package` overrides the default registry name.
Go is implied by `go/go.mod` and `metadata.version`.

| Package metadata | Identity fields | Default package |
| --- | --- | --- |
| `python/pyproject.toml` | `[project].name`, `[project].version` | `dex-connector-<slug>` |
| `typescript/package.json` | `name`, `version` | `@superdurable/connector-<slug>` |
| `java/gradle.properties` | `group`, `artifactId`, `version` | `io.superdurable:dex-connector-<slug>` |
| `rust/Cargo.toml` | `[package].name`, `[package].version` | `dex-connector-<slug>` |

The package metadata version omits the leading `v`. The slug comes from the
connector path below `connectors/` with `/` replaced by `-`. The public
catalog records language availability and versions. See
[Release order](versioning-and-releases.md#release-order) for SDK requirements.
Python import paths replace `/` and `-` with `_`; a path beginning with a digit
gets a leading `_`, so `connectors/365api` imports as `dex_connectors._365api`.
Each list names exactly the operations or Triggers implemented by that language
package; use `[]` when none are implemented. Go supports all declared operations
and Triggers. For example, `python: {version: v0.1.0, operations: [getMessage],
triggers: []}` advertises only the Python `getMessage` Step. The catalog records
the languages for each operation and Trigger; Go-only entries omit that field.

`connectorctl generate` also writes `dex-connector.json` for Python and
TypeScript packages. Python places it in
`python/src/dex_connectors/<slug_with_underscores>/` and TypeScript places it
beside `typescript/package.json`. Java packages place the descriptor in
`java/src/main/resources/META-INF/dex-connectors/<connector path>/`, where the
path starts below `connectors/`. Rust packages place it beside `rust/Cargo.toml`.
Check in the generated files and
run `connectorctl generate --check <connector.yaml>` to detect drift. The JSON file
maps the manifest's operation factories, branch IDs and optional status, package
identity, and fields used by Dex CLI's Python and TypeScript source analyzers.
It also carries each operation's input type, input JSON Schema, and model-facing
description, plus any reviewed `agent` block; see
[Agent tool metadata](#agent-tool-metadata).
Only listed operation and Trigger factories are generated. Each listed Trigger
maps to its static binding factory, as Go's `DefineXTriggerBinding`. TypeScript
names it `defineThreadReplyCreatedTriggerBinding`, with the `connectionName`,
`bindingName`, and `configurationUI` fields. Python names it from the Trigger
name, as `define_thread_reply_created_trigger_binding`, with the
`connection_name`, `binding_name`, and `configuration_ui` keyword arguments.
A Python Flow class returns its bindings from `get_connector_trigger_bindings`
as one static list of factory calls, which the Dex analyzer reads. The method
body must be that single `return [...]` statement: Dex CLI v1.47.3 counts a
docstring as a second statement and rejects the Flow with
`connector_trigger_bindings_dynamic`, so Dex Web shows no Trigger bindings.
Document the method with a comment above it instead; this is the one exception
to documenting public methods with docstrings. Binding names may be module
constants, but the same Flow's `get_flow_type` must return a string literal
(`dynamic_type_name` otherwise) and each `StepRef` must name its Step with a
literal (`unknown_step_target` otherwise). Run `dexcli visualize` on the Flow
to confirm the analyzer reads its bindings. A package
lists a Trigger only when it exports that binding factory from its package root.
A Python package that lists a Trigger requires `dex-connectors-sdk>=0.11.0,<1`.

When a connector declares token renewal grants, `connectorctl generate` also writes the grant configuration for its declared Java and Rust packages. Java connectors load `refresh-authorization.json` beside `operation-definitions.json` in the connector's JAR resources. Rust packages can embed `src/generated_refresh_authorization.json` with `include_str!`. Pass the decoded object to the SDK's `ManifestCredentialRefreshDriver` and resolve credentials for each provider call. These files contain field names and grant settings. The connection store holds the actual credentials.

For a declared Python package, generation also writes its `_generated/` module:
Go-derived operation dataclasses, Config and Credentials, operation definitions
and branch constants, Step factories, connection bindings, and manifest mock
outcomes. For each listed Python Trigger it adds the event and configuration
dataclasses, a `<NAME>_TRIGGER_DEFINITION` constant, and, in
`_generated/triggers.py`, the binding factory and a
`decode_<name>_trigger_configuration` function that applies Go's strict
JSON rules before the Dex codec: it rejects unknown fields at any depth and
a value of the wrong JSON type, such as a string for a list field, and treats
null as the field's default unless the field accepts None. Each failure,
including a codec error, raises `ValueError` naming the Trigger.
The package's hand-written `triggers.py` re-exports them beside the provider
transport; a `# connectorctl: handwritten facade` marker in it suppresses the
generated module, as for `steps.py`. Run `connectorctl generate --lang python <connector.yaml>` to update
only these Python files; `--lang python --check` verifies them without writing.
Python generation requires `python3` on `PATH`.
The default `generate` and `generate --check` include them. The manifest selects
the Python operations in the order used by generated connection constructors,
and defines their identities, branches, settings, and
mock scenarios. The named Go input and output structs define model fields and
JSON names. Existing generated Python model names remain reserved when Go types
are added; a collision fails generation instead of renaming a published class.
`omitempty` and `omitzero` make a key optional; a nilable Go value
without either option remains a required key that may be null. Embedded structs
follow `encoding/json` field selection, and named constants use open string or
integer types so unknown provider values remain decodable. An optional Go
pointer becomes `T | None`: `None` omits the key, while `False`, zero, and empty
collections remain present. A nonpointer Go slice uses an empty tuple; JSON
null decodes to that tuple, which emits an empty array unless the field omits
empty values. Other nilable fields can retain and emit JSON null. Keep provider
HTTP behavior and each operation's invocation in hand-written modules. For a Go slice tagged
`connectorInputDefault:"null"`, Python preserves an omitted or null value as
`None` and an empty array as an empty tuple. `connectorInputDefault:"absent"`
accepts exactly three field forms; generation rejects it elsewhere:

- an optional Go slice, when an empty array clears provider state;
- an optional Go map, when the provider distinguishes omission from an empty
  object;
- a `json.RawMessage`, when the provider distinguishes omission from explicit
  JSON null.

An omitted argument omits the key, but the default differs by form. A slice or
map field defaults to `None`, and an explicitly empty tuple or empty mapping
stays present. A `json.RawMessage` field defaults to the internal
`_ABSENT_JSON` marker, so passing `None` explicitly emits JSON null. Python
constructors preserve these distinctions through the Dex codec and provider
request.

Preserve historical Python constructors and mock names
through hand-written facade modules when they differ from the canonical
Go shape. A facade containing `# connectorctl: handwritten facade` owns its
Step, connection, or mock component and suppresses that generated file. Do not
edit `_generated/` files directly.

Generated Python configuration uses manifest defaults, validates enum choices,
and decodes `stringList` values as tuples. A missing optional field without a
default uses its Go zero value; a missing required field without a default
fails. Generated mock packages use the Go package name with a `mock` suffix. If
a historical public model name differs from a Go inline model, add
`# connectorctl: model-alias GoName=PublicName`
to the hand-written `models.py` facade so generated mocks use the public name.
When a generated result contains a historical public model, define that class
in `_compatibility_models.py` and re-export it from `models.py`. Generated
containers then use the same record type for annotations and Dex decoding.
Keep the compatibility module independent of generated models to avoid a
circular import.

TypeScript packages can list Go model names in
`spec.languages.typescript.exactIntegerModels` when an integer may exceed the
JavaScript safe range. Their `int` and `int64` fields, including fields in
arrays or maps, use `SignedInteger`. The same selection treats `encoding/json.Number`
fields as signed 64-bit integers. Select such a model only if its provider
operations validate that every one of those fields contains an integer in range. Select each nested record that owns an
integer field. The generated `exactIntegerJSONCodec` preserves integer tokens
through receiving Steps, Attributes and client reads. See the runnable
[Resend request log Flow](../connectors/resend/typescript/examples/resource-queries/get-log.ts).

Runtime arguments such as `connection`, `map_to_operation_input`/
`mapToOperationInput`, and `step_options_override`/`stepOptionsOverride`
remain factory inputs; the Dex 1.28.0 schema has no mapping keys for them.
Python factories accept `step_type`, `annotations`, `connection`,
`connection_name`, `map_to_operation_input`, one keyword per snake-case branch,
`result_attribute`, and `step_options_override`; they may also accept
`step_input_type` for the concrete Dex Step input type. TypeScript factories
accept one config object with `stepType`, `annotations`, `connection`,
`connectionName`, `mapToOperationInput`, one property per exact branch ID,
`resultAttribute`, and `stepOptionsOverride`. TypeScript factory names use
`goName` exactly, including acronyms. `step_input_type`, `connection`, input
mappers, and Step options are runtime inputs, so the static analyzer does not
map them. The OpenAI Python factory also accepts its existing configuration UI
and progress and text Stream options; static analyzer mappings for those options
await matching schema support. Trigger binding factories are emitted only for
the Triggers a language package lists. The vendored
[`dex-connector.schema.json`](../schema/dex-connector.schema.json) is a copy of
Dex `cli/internal/flowviz/dex-connector.schema.json` from `cli-v1.38.0`, plus
`agent.branches`. Dex owns the file, and its analyzers reject unknown fields, so a
new field lands and releases in Dex CLI before this repository generates it.
`agent.branches` is the exception: Dex CLI 1.38.0 decodes the `agent` block
without rejecting unknown fields, so it accepts the field, and Dex's copy of the
schema adds it later. The minimum Dex CLI for these packages is 1.38.0; see
[Generated input schema](#generated-input-schema).

Java and Rust packages get their operation definitions from the same manifest.
Java packages load `operation-definitions.json` beside the embedded connector descriptor.
Rust packages import `src/generated_definitions.rs`.

For each Trigger listed in a Java or Rust package, the generator writes its definition
and static binding factory. Java applications call the factory on
`GeneratedTriggerBindings` under `io.superdurable.dexconnectors`, in the subpackage
named by `spec.codegen.go.package`. Rust connectors include
`src/generated_trigger_bindings.rs` as a module and re-export its factories from the
crate root. The factory accepts the connection name, binding name, and optional
configuration UI, and validates them at construction. Declare a Trigger in the
language manifest once its provider event source and delivery path are implemented.

For providers exposing a bearer-authenticated model list, `spec.codegen.modelCatalog`
can generate the Java and Rust `listModels` clients. Set the default HTTPS `endpoint`
and `providerLabel`, along with `keyPrefix` when the provider requires one.
When the manifest declares a configurable `baseUrl`, the endpoint must begin with
that default URL and a slash. Java and Rust preserve the remaining request path
when the application supplies a trusted base URL. `maxKeyBytes` sets the maximum
bearer credential length in bytes (1024 by default). Set `readRejectedBody` when
the Go implementation bounds a definitive HTTP error body before classifying its
status. List provider-specific validation responses in `validationStatuses`.

For a provider-specific output, set `connectorResponse: true`. The type named
by the operation's `outputType` supplies `fromProviderModels` in Java and
`from_provider_models` in Rust's `model_response` module.
Each decoder receives the provider data array and a predicate that detects
credential echoes when the provider contract requires rejection. It returns the typed output,
or signals invalid provider data with Java `null` or Rust `None`.
The shared client enforces request, retry, byte-limit and envelope validation.
The `objectTags` setting accepts `lowercase` (the default), `uppercase`, or `absent`
for the response's list tag. The built-in decoder also validates the model tag,
returns its total model count, and retains at most fifty model IDs in provider order.
Set `jsonContentType: true` when the provider requires a JSON Content-Type on the GET.
The [365 API manifest](../connectors/365api/connector.yaml) includes the complete
declaration. Run the package's Go-recorded scenarios to verify the provider contract.

For every declared TypeScript package, `connectorctl generate` also writes
`typescript/src/generated/{models,definitions,steps,connection,mock}.ts`.
Operation models come from the manifest's named types in the connector Go
module. `internal/codegen/gomodel` loads their `encoding/json` shape into a
language-neutral graph. `omitempty` and `omitzero` make a key optional;
the IR keeps `HasPresence` for pointer fields so a present zero value remains
distinct from an absent key. A non-nil pointer to a nil slice or map can still
emit `null`, as can a pointer field promoted through an embedded struct.
Required keys stay required in generated validators; mock fixtures alone fill
missing Go zero values before validation.
Untagged embedded structs flatten according to Go's field conflict rules, and
tagged embedded structs remain nested. Named string enums accept every string,
including the listed constants and future provider values; the TypeScript type
retains the known literals for completion. Only recursion cycles use `z.lazy`,
so ordinary model validators retain `ZodObject` methods. External model names
use the package and type name, with an import-path hash only for collisions.
If a new operation creates a collision with a short name in the checked-in
generated models, generation fails before writing files and names both Go types.
Rename the new Go package or type to preserve the published model name.
Future emitters using `gomodel.Load` must pass their checked-in public model
names to apply the same guard.
`time.Time` is an ISO datetime string, and byte slices without element marshalers
(including named byte elements) are base64 strings. `json.RawMessage` or `any` is unknown. A named
type with both `MarshalJSON` and `UnmarshalJSON` is an opaque JSON value;
unsupported tag options and other custom marshalers stop generation.
Generated timestamp inputs follow Go `time.Time.UnmarshalJSON`: they accept
comma fractions, fractional precision beyond nine digits (which Go truncates),
and offsets with minute `60` or hour `24`. For values Go can marshal, generated
string models emit the exact `time.Time.MarshalJSON` spelling. Go itself cannot
marshal offsets of 24 hours or more; string models retain those accepted inputs.

Python packages that need all nine fractional timestamp digits set
`spec.languages.python.timestampFormat: rfc3339Nano`. Generated `time.Time`
fields then use RFC 3339 strings. The generated constructor accepts aware
`datetime` values at runtime and formats them as Go does; strings retain all
nanoseconds and are validated and canonicalized. Default `datetime` models
also parse Go-accepted strings at construction, but raise a field-named error
for year zero, offsets of 24 hours or more, or nonzero precision beyond six
fractional digits because Python `datetime` cannot preserve those values.
Result decoding retains the
canonical string. A defaulted zero time is `0001-01-01T00:00:00Z`. This is an
opt-in public model type change; existing packages keep their `datetime` fields
until their own release chooses it. TypeScript already uses ISO datetime strings
and keeps all fractional digits.
Go `int64` values use TypeScript `number`; applications must keep them within
JavaScript's exact integer range (±(2^53−1)). Generated definitions, branch IDs, operation-specific object
factories, connection helpers, and mock cases come from `connector.yaml`.
Run `go run ./cmd/connectorctl generate --lang typescript <connector.yaml>`
to update only the TypeScript files. Add `--check` before or after `--lang` to
reject drift. The ordinary generate command updates all generated
files. Generated TypeScript files depend only on other files in `src/generated/`
and the connector SDK; hand-written adapters import them. Generated Step
factories and connections accept typed operation adapters when the public
TypeScript input or result differs from the Go JSON model.
`make test-common-root-go` installs the Stripe compiler dependencies and runs the
golden and catalog compile tests in CI. For a focused local run, after
`npm ci --prefix connectors/stripe/typescript`, run
`TS_CODEGEN_COMPILE=1 GOWORK=off go test ./internal/codegen ./cmd/connectorctl -run 'TestCatalogGeneratedTypeScriptCompiles|TestNonLegacyTypeScriptGoldenDefaultGeneration'`
to compile every catalog connector's generated TypeScript and parse its mock
scenarios without checking generated catalog output into the repository.

Keep a small hand-written adapter when a public TypeScript contract cannot be
derived exactly from the Go JSON shape, such as a narrower application input
enum, normalized provider response, or provider-specific
credential decoding. Re-export generated contracts where they match and keep
the adapter's exported names stable. The checked-in runnable examples remain
the consuming application for each package; changing generated Step or mock
behavior requires running that package's TypeScript checks and example tests.

Generated Python project connections for manifests with a
`privateNetworkHTTP` token endpoint create a DNS-pinned policy client and reject
an injected `http_client`. The policy client is also used by the generated
operation adapter. Generated TypeScript project connections do not inject a
refresh `fetch`; application refresh drivers must leave `fetch` unset for this
policy so the SDK uses its pinned transport.

The Python build backend must include the JSON as package data: in the source
and sdist under `src/dex_connectors/<slug_with_underscores>/`, and in the wheel
under `dex_connectors/<slug_with_underscores>/`. If the npm
package declares a `files` list, include `dex-connector.json` in that list
beside the built code. Inspect both archives before publishing; release
validation rejects missing or misplaced files.

The manifest's `releaseTag` is the **Go connector release tag**
`connectors/<connector-directory>/go/<metadata.version>`. Dex Web reads that
release's `connector-release.json` and UI assets for Connections. Each language
release also carries its own `connector-release.json`; see
[Connector language release metadata](versioning-and-releases.md#connector-language-release-metadata).
The `package` object separately records the registry package name or Maven
coordinate and its own version.
Before a language package is published, release validation requires that Go tag
to be reachable from `main` and its GitHub release to contain
`connector-release.complete`. The built wheel, sdist, npm tarball, Java runtime
JAR, or Rust crate must contain the descriptor with the released package version. A
release dry run checks the manifest identity and archives without requiring the
new Go release to have been published yet.
Language release candidates have the same completed Go release prerequisite;
their build stamps only the temporary package copy of the JSON to the candidate
package version.

An operation declares:

- stable lower-camel `name` and exported `goName`;
- exported local Go `inputType` and `outputType`;
- Query or Mutation kind and idempotency requirement;
- every stable branch, including defect and Mutation uncertainty only when the
  request may have reached the provider, its `repeatOnUnknown` tier forbids
  another send, and read-back cannot confirm the outcome;
- `optional: true` on every branch that is not a happy path; `defect` is always
  optional, and `connectorctl validate` rejects a required one;
- `retired: true` and `retiredReason` on a released branch the connector no
  longer selects; see [Retired branches](#retired-branches);
- progress capabilities used to generate typed Stream fields;
- `authorization: required` for operations that require an authorized
  connection, or `none` for public operations;
- Dex Execute timeout, retry, heartbeat, and durability defaults;
- optionally, an `agent` block with the result of reviewing the operation for
  agent use; see [Agent tool metadata](#agent-tool-metadata).

Omit `execution.retry` for the Connector Step Execute default: one-second
initial delay, coefficient 2, five-minute maximum delay, unlimited attempts
(`maximumAttempts: 0`), and one-hour total duration. An explicit policy must
set positive `initialInterval`, `maximumInterval`, and `totalDuration`, plus
`backoffCoefficient` of at least 1; `maximumAttempts` is optional and zero
means unlimited. A policy with limited attempts or a duration below one hour
must include `reason.kind` (`billedOperation`, `personWaiting`, or
`duplicateWriteRisk`) and a sentence in `reason.explanation`. A policy that is
not shorter must omit the reason. Applications can replace the entire policy
per Step with `StepOptionsOverride.ExecuteRetry`.
`executeMethodTimeout` must be shorter than the policy's `totalDuration`,
including the one-hour duration used when `execution.retry` is omitted.

Declare a branch for each definite business outcome the application may need
to handle, such as `notFound` or `providerRejected`. Return Retry for transient
failures that are safe to repeat; the Step retries until its budget runs out,
then the Flow fails unless `ExecuteFailure` routes to a recovery Step.
A definite error, such as a bad request or a provider refusal, selects its
branch and never repeats. An unknown outcome, such as a timeout, a connection
lost after dispatch, or a 5xx, repeats as `execution.repeatOnUnknown` allows:

```yaml
execution:
  executeMethodTimeout: 30s
  durability: sync
  dispatchFence: true
  repeatOnUnknown: limited
  maxSends: 3
```

| Field | Values | Default |
| --- | --- | --- |
| `repeatOnUnknown` | `safe`: reads, an idempotency key, an absolute replacement, upsert, or delete, or a harmless repeat; retry within the Step retry policy. `limited`: a duplicate is acceptable, such as an email, a chat message, a ticket, an SMS, or a billed LLM call; read back when possible, then resend while possible sends stay below `maxSends`. `unsafe`: a duplicate does real, hard-to-undo harm; read back only and never resend. | `safe` for a Query and for a Mutation with `agent.retry: safe`; otherwise `limited`. |
| `maxSends` | 2 to 10, only for `limited`. It caps the possible sends of one Call ID, not attempts; the retry policy still bounds attempts. | 3 |

A Query may only be `safe`. Choose `unsafe` almost never: adding one requires a
GitHub issue that mentions the repository owner and explains why the duplicate
harm outweighs never repeating. When repeat safety depends on content the
application supplies, such as SQL `execute` or a generic HTTP `sendRequest`, keep
the generic operation `safe` and add a separate `unsafe` `*NonIdempotent`
operation, such as `executeNonIdempotent` or `postNonIdempotent`.

`uncertain` is limited to a write that may have reached the provider and cannot
be confirmed by read-back once its tier forbids another send: always for
`unsafe`, and when `maxSends` is reached for `limited`. A transport failure
before the request left the process, a 429, and a 503 return Retry. Exhausted
retries never become uncertainty. Every `limited` or `unsafe` Mutation,
including one that omits `repeatOnUnknown` and so defaults to `limited`, must
declare an optional `uncertain` branch; `connectorctl validate` and the
manifest JSON Schema reject one without it or with an `uncertain` branch
that is not `optional: true`.

For a module whose `go/go.mod` requires `sdkgo` v0.37.0 or later, `connectorctl
generate` writes the resolved tier and cap into each Mutation definition
(`RepeatOnUnknown` and `MaxSends`) and adds a `MaxSends` field to the Step
factory config of a `limited` or `safe` Mutation. On a `safe` one the field is
accepted for compatibility and ignored, so moving an operation from `limited` to
`safe` breaks no caller. On a `limited` one an application sets it, from 1
(no resend) to 10, to change one Step's cap; a raised cap also widens a manifest
retry policy that limits attempts by the difference. A `limited` operation's code
passes `call.MaxSends()` to `singledispatch.WithMaxSends`, so the manifest stays
the only source of the number. A module requiring an earlier `sdkgo` gets none
of these fields; its generated code is unchanged.

Python and TypeScript packages follow their own SDK requirement, not the Go
module's. When the `[project].dependencies` of `python/pyproject.toml` admit no
`dex-connectors-sdk` release before 0.10.0 (one requirement without a marker
whose `==`, `>=`, `~=`, or `>` versions set that floor), each generated Mutation
definition gets `repeat_on_unknown`, a `limited` one also gets `max_sends`, and
a `limited` or `safe` Mutation's Step factory gets `max_sends_override`, ignored
on a `safe` one; a `safe` TypeScript factory likewise accepts and drops `maxSends`. Optional
dependencies and dependency groups do not count. When the `dependencies` of
`typescript/package.json` pin `@superdurable/connectors-sdk` to exactly 0.11.0
or later, each generated Mutation definition gets `repeatOnUnknown`, and a
`limited` one also gets `maxSends`; `devDependencies` and `peerDependencies` do
not count. Any other requirement, such as a range, a wildcard, a pre-release, or
an earlier release, keeps the earlier output.

### Retired branches

Removing a released branch breaks applications that wire it, so a branch the
connector no longer selects stays declared and is marked retired:

```yaml
branches:
  - {id: invalidResponse, goName: InvalidResponse, description: "No longer selected; an accepted reply that does not decode selects uncertain instead.", optional: true, retired: true, retiredReason: "An accepted reply whose part does not decode may exist, so the operation selects uncertain instead."}
```

- A retired branch must be optional and must not be `defect`, because local
  failures can always select `defect`.
- A `limited` or `unsafe` Mutation, including one that omits
  `repeatOnUnknown` and so defaults to `limited`, cannot retire `uncertain`:
  it selects `uncertain` when the send cap is reached without a confirmed
  write, and retiring the branch would hide that path.
- `retiredReason` is required with `retired: true`. It states why the branch
  is no longer selected and what the connector selects instead. It is not
  allowed on a branch that is not retired. Keep the `description` accurate as
  well, because it is what applications read.
- Code generation ignores both fields. The branch keeps its identity, its Go,
  Python, and TypeScript constants, and its factory target, so existing
  applications compile and run unchanged.
- Conformance replay does not require a scenario for a retired branch, and it
  rejects any scenario that selects one. A retired `uncertain` branch also
  removes the uncertainty-scenario requirement.
- Retire a branch only when no code path in any language selects it. A branch
  that a `safe` Mutation can no longer reach needs no marker, because replay
  already exempts its `uncertain` and `invalidResponse` branches.

`auth.oauth2.protocol` distinguishes plain OAuth 2.0 from OpenID Connect. It
defaults to `oauth2` for existing manifests. An `oidc` manifest must also
declare HTTPS issuer, discovery, and UserInfo endpoints and require a nonce.
The application owns state, PKCE verifier, nonce, callback validation, and
one-time token lifecycle; connector credentials remain typed secret fields.
Every `oauth2` block declares `pkce` explicitly: `true` when the provider
supports PKCE for the authorization code flow, `false` otherwise.

Providers that issue more than one OAuth token declare `userScopes` and map
token-response JSON paths to credential fields. Fields without a mapping are
entered through a host-owned secret form and never sent to Connector Studio.

Every credentialed connector also declares `auth.guide`. Dex Web presents its
starting URL and ordered provider-console steps before any credential fields.
The steps name the exact page path and creation action; OAuth guides also tell
the author to register the Redirect URI that Dex Web displays and makes
copyable.

```yaml
guide:
  startURL: https://provider.example/settings/keys
  steps:
    - Open Settings > API keys and choose Create key.
    - Copy the secret shown once and store it in the field below.
```

```yaml
oauth2:
  scopes: [chat:write]
  userScopes: [channels:history]
  credentialMappings:
    - {credential: bot_token, source: access_token}
    - {credential: user_token, source: authed_user.access_token}
```

When a required credential is available from a read-only provider identity
endpoint, declare `credentialDerivations` instead of rendering a duplicate
free-text field. Dex Web calls the HTTPS endpoint with the new access token,
extracts the named string claim, and, when `verifiedBy` is present, accepts it
only when that boolean claim is true.

```yaml
credentialDerivations:
  - credential: primary_email
    endpoint: https://openidconnect.googleapis.com/v1/userinfo
    source: email
    verifiedBy: email_verified
```

```yaml
auth:
  type: oauth2
  connectionKind: linkedin-oidc
  oauth2:
    protocol: oidc
    authorizationEndpoint: https://www.linkedin.com/oauth/v2/authorization
    tokenEndpoint: https://www.linkedin.com/oauth/v2/accessToken
    scopes: [openid, profile, email]
    pkce: true
    oidc:
      issuer: https://www.linkedin.com
      discoveryEndpoint: https://www.linkedin.com/oauth/.well-known/openid-configuration
      userInfoEndpoint: https://api.linkedin.com/v2/userinfo
      nonceRequired: true
```

Do not copy that example's scope names into a Google manifest. A manifest with
`spec.provider: google` names every scope except `openid` by its canonical URI,
such as `https://www.googleapis.com/auth/userinfo.email` and
`https://www.googleapis.com/auth/userinfo.profile`, never the `email` and
`profile` aliases listed in Google's
[scope reference](https://developers.google.com/identity/protocols/oauth2/scopes).
Google's token response reports an alias grant under its canonical URI, and
Dex Web matches granted scopes literally, so an alias request fails the OAuth
callback with `CONNECTOR_OAUTH_SCOPE_INSUFFICIENT`. `connectorctl` tests reject
any registered Google connector that requests an alias in `scopes` or
`userScopes`.

`connectorctl generate` creates the connector-specific Config, Credentials,
Connection, branch constants, definitions, output aliases, config structs, and
factory functions. Applications use those factories directly, such as
`openai.NewCreateResponseStep`, while generic SDK factories remain an advanced
escape hatch.

The generated surface also includes `NewProjectConnection` and a required
`ConnectionName` field on every operation and Trigger factory config.
`NewProjectConnection` decodes every manifest authentication field, including
multiple optional secret fields, without assuming a single-token OAuth
response. Keep secret
fields typed as `secretString` so code generation constructs `SecretString`
at the provider boundary.

### Endpoints and scopes from connection settings

A connector for an OAuth 2.0 or OpenID Connect server that the connection owner
chooses cannot know the server's URLs. `authorizationEndpoint`,
`tokenEndpoint`, the `oidc` `issuer`, `discoveryEndpoint` and
`userInfoEndpoint`, a `credentialDerivations` `endpoint`, and `scopes` may each
name a connection setting instead of a constant:

```yaml
configuration:
  fields:
    - {name: authorizationEndpoint, goName: AuthorizationEndpoint, type: url, description: "...", required: true}
    - {name: tokenEndpoint, goName: TokenEndpoint, type: url, description: "...", required: true}
    - {name: scopes, goName: Scopes, type: stringList, description: "...", required: true}
auth:
  type: oauth2
  oauth2:
    authorizationEndpoint: {fromSetting: authorizationEndpoint}
    tokenEndpoint: {fromSetting: tokenEndpoint}
    scopes: {fromSetting: scopes}
    pkce: true
```

`fromSetting` is the only key of the mapping. It names a `required: true`
configuration field of type `url` for an endpoint and `stringList` for
`scopes`. A single-method `spec.auth` reads `spec.configuration`; a method in
`auth.methods` reads `spec.configuration` and its own `configuration.fields`,
never another method's. The value is a connection setting, so it is never
secret, and the connection stores it under the field name. A field that
supplies an endpoint needs no default: the connection owner enters it.

An endpoint written as a string keeps today's rule: an absolute HTTPS URL. An
endpoint that names a setting carries no scheme rule in the library, because
only the consumer knows where the value comes from. The consumer that reads
the setting decides whether plain HTTP is acceptable, such as for an identity
provider on a private network. Generated `Config.Validate` requires only an
absolute URL for a `url` field.

Release metadata writes a fixed endpoint or scope list as before and a
reference as `{"fromSetting": "<field name>"}`, so a consumer that reads the
metadata must accept both forms for every field above.

### Multiple authentication methods

Use `auth.methods` when one named connection can use more than one provider
authentication model. Every method has a stable lowercase kebab-case ID, such
as `google-oauth`, its own fields, guide, and optional OAuth metadata.
`defaultMethod` must identify the method the setup UI selects first; mark at
most one method `recommended`. The same declaration selects the method when
an older stored credential has a blank or absent `auth_method`; generated Go,
Python, and TypeScript decoders use it before validating method fields.

```yaml
auth:
  defaultMethod: google-oauth
  methods:
    - id: google-oauth
      displayName: Google OAuth
      description: Authorize an individual Google or Workspace account.
      recommended: true
      type: oauth2
      connectionKind: gmail-google-oauth
      fields:
        - {name: oauth_client_id, goName: OAuthClientID, type: string, description: OAuth application client ID., required: true}
        - {name: oauth_client_secret, goName: OAuthClientSecret, type: secretString, description: OAuth application client secret., required: true}
        - {name: access_token, goName: AccessToken, type: secretString, description: Short-lived access token produced by OAuth., required: true}
        - {name: refresh_token, goName: RefreshToken, type: secretString, description: Long-lived refresh token produced by OAuth., required: true}
      guide:
        startURL: https://console.cloud.google.com/apis/credentials
        steps: [Create a Web application and add the Redirect URI shown by Dex Web.]
      oauth2:
        authorizationEndpoint: https://accounts.google.com/o/oauth2/v2/auth
        tokenEndpoint: https://oauth2.googleapis.com/token
        authorizationParameters: {access_type: offline, prompt: consent}
        clientIDCredential: oauth_client_id
        clientSecretCredential: oauth_client_secret
        scopes: [openid]
        pkce: true
    - id: workspace-service-account
      displayName: Workspace service account
      description: Use administrator-managed domain-wide delegation.
      type: serviceAccount
      connectionKind: gmail-workspace-service-account
      fields:
        - {name: service_account_key, goName: ServiceAccountKey, type: secretString, description: Service-account JSON key., required: true}
        - {name: delegated_user, goName: DelegatedUser, type: string, description: Workspace user to impersonate., required: true}
      guide:
        startURL: https://console.cloud.google.com/iam-admin/serviceaccounts
        steps: [Create a service account and enable domain-wide delegation.]
```

A connection selects exactly one method. Generated credentials include
`AuthMethodID` plus the union of method fields, and only the selected method's
required fields are validated. The project connection stores the selected
method as `auth_method` in the credential and as `AuthMethodID` in the
connection configuration.

For generated Python project connections with optional credential fields, a missing or
blank optional credential resolves as an empty value, while required credentials
must be nonempty. Blank optional configuration fields use their manifest default
or type zero value. TypeScript credentials mark optional fields with `?` and
accept blank strings without runtime credential decoding.

The optional `auth.methodLabel` is the singular noun the setup UI uses for a
method, such as `Provider`. It is 1 to 32 characters without surrounding
whitespace, and only a manifest with `methods` declares it.

A method may declare non-secret `configuration.fields`, such as a Claude
workspace ID that only the Claude method uses. They take the same types as
`spec.configuration.fields`, never `secretString`. Their names are unique
across `spec.configuration.fields` and every method's configuration fields,
and no name repeats a credential field. The setup UI shows them with their
method, and `required: true` means required while that method is selected.
Code generation adds each one to `Config` as an optional field: `Config`
validation checks its type and never requires it.

`auth_method` and `AuthMethodID` are reserved for the selected method; no
credential field may use them as its name or `goName`.

#### Several API-key methods

[schema/testdata/api-key-methods.yaml](../schema/testdata/api-key-methods.yaml)
declares one `apiKey` method per model provider, and each connection selects
one of them. `methodLabel: Provider` names its methods, and each method's
`configuration.fields` hold that provider's non-secret settings, such as the
Claude workspace ID. See
[Generated Config and Credentials](connector-contract.md#generated-config-and-credentials)
for its generated code.

#### Studio unit for a connection field

A `spec.configuration` field may declare `studioUnit: {unit, port}`. Once the
connection is saved, the connection form renders that Studio unit for the field
instead of a plain input, and the unit's output port writes the value. In
[schema/testdata/api-key-methods.yaml](../schema/testdata/api-key-methods.yaml),
the `model` field uses the `modelPicker` unit's `model` port.
`unit` names a `spec.studio.units` ID, and `port` names one of that unit's
outputs whose type equals the field type, such as `string` for a `string`
field. Credential fields and method configuration fields cannot declare
`studioUnit`. A host that does not support it shows the plain input.

A Trigger declares a typed provider event and its binding-configuration type.
The application decides whether an event starts a Flow, invokes an RPC, or uses
another target:

```yaml
triggers:
  - name: channelThreadCreated
    goName: ChannelThreadCreated
    eventType: MessageEvent
    configurationType: ChannelThreadCreatedTriggerConfiguration
    description: Receive a matching top-level channel message.
```

Code generation creates the direct `New<Trigger>Trigger` factory and its
binding definition. The connector's project runner loads the stored bindings
and keeps acknowledged events in their durable project inboxes. The
provider implements the generated source hook and owns transport acknowledgement,
reconnection, filtering, and event decoding. The application selects the target
and owns Flow ID, start-input, and RPC mapping.

```bash
go run ./cmd/connectorctl validate connectors/openai/connector.yaml
go run ./cmd/connectorctl generate connectors/openai/connector.yaml
go run ./cmd/connectorctl generate --check connectors/openai/connector.yaml
```

Adding a connector also requires its own `go/go.mod`, README, generated file under `go/`, and
tests. Add its repository-relative directory to the sorted root `catalog.yaml`.
That membership entry is the only shared inventory change. Its README owns the
provider architecture, security boundary, runnable examples, and verification.
Directories may have any depth below `connectors/`. The first directory is
the company: `metadata.company` must slug to that folder, and the folder
must contain `logo.svg`.

```bash
go run ./cmd/connectorctl catalog --check --catalog catalog.yaml
go run ./cmd/connectorctl catalog --catalog catalog.yaml --output dist/pages/catalog.yaml
```

CI rejects unregistered, missing, unsafe, or symlinked connector paths.
Connector `go/go.mod` files must require an already-published SDK release and
cannot contain `replace`, pseudo-version, branch, or commit dependencies. A
required connector module must use a released, complete tag, and no other
module from this repository may be required; see
[Connector dependencies](versioning-and-releases.md#connector-dependencies).
The Dex Go SDK requirement is a minimum; see
[Dex versions](versioning-and-releases.md#dex-versions).

## Directory categories

`metadata.categories` places the connector in the directory site's category
navigation at connectors.superdurable.io. It is required and lists one or two
category IDs with no duplicates:

```yaml
metadata:
  name: hubspot
  displayName: HubSpot
  description: Search, read, upsert, and update HubSpot CRM contacts, companies, and deals.
  company: HubSpot
  categories: [crm-sales, marketing]
  version: v0.24.0
```

The first ID is the primary category, shown on the connector's card. Choose the
category a user would browse first to find the provider's main job. Add a
second ID only when the connector is just as useful for another job, such as
HubSpot's marketing contacts or Pinecone's vector storage. A connector appears
under both categories, and each category count includes it. Changing
categories does not change generated code and needs no version change.

`schema/connector_categories.go` owns the taxonomy. `connectorctl validate`
and `connectorctl catalog --check` reject unknown IDs, and the generated catalog
carries every category's ID, name, and description to the site.

| ID | Name | Use for |
| --- | --- | --- |
| `ai` | AI & Machine Learning | Model inference, embeddings, speech, and vector search. |
| `communication` | Communication | Team chat, email, SMS, messaging apps, and meetings. |
| `marketing` | Marketing | Email marketing, marketing automation, advertising, SEO, and websites. |
| `social-media` | Social Media | Social networks, publishing, and video platforms. |
| `crm-sales` | CRM & Sales | Contacts, leads, deals, and sales pipelines. |
| `customer-support` | Customer Support | Help desks, shared inboxes, tickets, and support conversations. |
| `productivity` | Productivity & Collaboration | Docs, notes, calendars, spreadsheets, tasks, forms, and whiteboards. |
| `project-management` | Project Management | Projects, issues, boards, and work tracking. |
| `files-documents` | Files, Documents & E-signature | File storage and sharing, documents, and electronic signatures. |
| `developer-tools` | Developer Tools & DevOps | Code hosting, cloud infrastructure, deployment, monitoring, queues, and HTTP APIs. |
| `databases-storage` | Databases & Storage | SQL and NoSQL databases, data warehouses, search indexes, and object storage. |
| `analytics` | Analytics & BI | Product analytics, web analytics, event tracking, and business intelligence. |
| `finance-payments` | Finance, Payments & Accounting | Payments, billing, subscriptions, invoicing, accounting, and banking. |
| `ecommerce` | E-commerce | Online stores, orders, and commerce platforms. |
| `hr-recruiting` | HR & Recruiting | Employees, payroll, time off, and applicant tracking. |
| `security-identity` | Security & Identity | Identity providers, user directories, and access management. |
| `data-search` | Search & Data APIs | News, market data, weather, media catalogs, and other public data APIs. |

Adding, renaming, or removing a category is a tooling change: update
`schema/connector_categories.go`, the `metadata.categories` enum in
`schema/connector-manifest.schema.json`, and this table together, and give the
category an icon in `site/src/Icons.tsx`; the site shows a generic icon until
then. A test fails when the schema enum and the Go taxonomy differ. Keep IDs stable,
because directory links such as `/#/?category=crm-sales` use them.

## Agent tool metadata

An agent host can offer a Connector operation to a model as a tool. Only reviewed
operations are offered. An operation without an `agent` block is not offered, so
a new operation never reaches a model by default.

```yaml
operations:
  - name: createRefund
    # ...
    agent:
      exposed: true
      approval: recommended
      retry: safe
      branches: {providerRejected: rejected, uncertain: unknown, invalidResponse: unknown}
      description: Refund part or all of one Stripe PaymentIntent. Give the amount in the currency's minor unit, such as cents.
```

| Field | Required | Meaning |
| --- | --- | --- |
| `exposed` | Yes | `true` offers the operation to agents. `false` records a review that declined it, which has the same effect as no block. |
| `approval` | No | `recommended` asks the agent host to stop for a person before the call runs. Leave it out to keep the host's default. Requires `exposed: true`. |
| `retry` | No | `safe` claims that repeating the call with the same Call ID, inside the operation's own Execute retry policy, cannot make a second effect. Absence means a repeat may not be safe. Mutations only. Requires `exposed: true`. It must agree with `execution.repeatOnUnknown`: an explicit `limited` or `unsafe` tier fails validation, and an omitted tier resolves to `safe`. |
| `branches` | No | Map from optional branch ID to `rejected` or `unknown`; see [Branch classification](#branch-classification). Requires `exposed: true`. |
| `description` | No | Text for a model choosing a tool. Requires `exposed: true`. Without it, the operation's `description` is used. |

Set `approval: recommended` when a person should confirm the call even though it
is safe to retry: money leaves, a legal document goes out, or one wrong call
changes many rows. Idempotency does not answer this question. The field is
metadata for the host, which may override it per tool.

Set `retry: safe` only when you can show the claim for this operation, such as a
provider idempotency key that outlives the retry window. A missing value fails
closed: a host treats the call as unsafe to repeat. `idempotency: required` does
not imply it, because every Mutation declares that. Do not set it because an
operation has `dispatchFence`, unless the fence holds on the host that runs it.
Retry and approval are independent: Stripe `createRefund` is safe to repeat and
still recommends approval.

The generated `dex-connector.json` derives the published agent block's `retry`
from the resolved tier: `safe` exactly when an exposed Mutation's
`repeatOnUnknown` is `safe`, absent otherwise. Released Dex agent hosts reject
any other `retry` value, so the tier itself travels in two further keys,
`repeatOnUnknown` and, for `limited`, `maxSends`. `connectorctl` writes them into
a language package's `dex-connector.json` only when that package passes its own
SDK gate above (`dex-connectors-sdk` 0.10.0 for Python,
`@superdurable/connectors-sdk` 0.11.0 for TypeScript), whatever the Go module
requires, so a package is advertised as resending only after it can adopt the
bounded-resend Fence. Older
hosts ignore the new keys and treat a call without `retry: safe` as unsafe to
repeat.

The claim covers one Call ID within the operation's own policy, and no more:

- The window is the manifest's `execution.retry`, or the one-hour default. A
  provider key expires, so keep that window inside its retention. An application
  or host that widens the policy with an Execute retry override takes on that
  check. Stripe keeps keys for 24 hours, so a widened window must stay at or under
  23 hours.
- A new Step execution gets a new Call ID, and so a new key. Nothing dedupes it
  against the earlier call.

### Branch classification

Branch IDs are the operation's own, so a host cannot tell from an ID alone
whether a branch other than the happy path left the provider unchanged. A model
that reads every such branch as "failed" calls again, and the new call has a new
Call ID, so a write that did happen happens twice. `agent.branches` answers that
question for each optional branch:

| Value | Meaning |
| --- | --- |
| `rejected` | The call changed nothing. The provider refused it, or the connector refused it before sending the request. A host may report the failure to the model, which may correct the input and call again. |
| `unknown` | The operation's effect may have happened. A host must not let the model repeat the call as if it had failed; it reports the outcome as unconfirmed. Mutations only. |

A host treats an optional Mutation branch that is not listed as `unknown`, and an
optional Query branch that is not listed as a failure. A missing entry therefore
fails closed. A host also treats a Mutation's `defect` as `unknown` whatever the
listing says, because the SDK selects `defect` for an invalid attempt after the
request may have been sent; listing it `rejected` has no effect. A Query's
`defect` follows the listing. Keys must be optional branch IDs of the operation;
the happy-path branch is the success and takes no entry. `connectorctl
validate` rejects any other key, `uncertain: rejected`, and `unknown` on a
Query.

Classify a branch by reading where the operation selects it, in Go and in each
language port, and asking whether the request had been sent:

- A branch selected only before the request leaves the process, such as local
  input validation, is `rejected`. On a Query this includes `defect`.
- A branch selected from a definite provider refusal, such as a 4xx in
  `providerRejected`, is `rejected`.
- A branch selected after the provider may have acted, such as `uncertain`, or
  `invalidResponse` after a 2xx, is `unknown`. Stripe `createRefund` reaches
  `invalidResponse` only after Stripe accepted the refund, so the refund exists.

List every optional branch of a reviewed Mutation other than `defect`, so the
map records each decision rather than leaving it to the default. If one branch
is selected both before and after the request is sent, it is `unknown`.

The listing is the contract, and a host trusts a `rejected` entry. The Go
Connector SDK adds one safety net for Go agent hosts (`sdkgo` v0.35.0 and
later): when a Mutation uses the `singledispatch` Fence and its checkpoint
cannot prove that no request reached the provider, any branch other than the
happy path is `unknown`, whatever the listing says. A Mutation with its own
checkpoint, or none, gets no such check, and a `rejected` entry on a branch it
selects after sending invites a duplicate write.

Write `agent.description` for a model, not a Connector author. State what the
operation does and what the model must supply. Leave out durability, retry, and
fence details. Do not name credentials or secrets.

Reviewing an operation means checking its description, its input fields, and the
harm a wrong call can do. Change this block in a pull request for that connector.
Moving `exposed` to `true`, or changing `approval` or `branches`, is a minor
release of each language package that should offer it. Go is one of those
languages once the connector's Go module has adopted agent tools (see
[Generated Go agent tools](#generated-go-agent-tools)): its Go minor release is
what reaches Go agent hosts, such as the Connectors MCP server.

### Generated Go agent tools

`connectorctl generate` writes `go/zz_generated_agent_tools.go` when the
manifest exposes at least one operation and `go/go.mod` requires `sdkgo`
v0.35.0 or later, the first release with agent tools. The file adds:

- `ExposedAgentTools() []sdkgo.AgentToolMetadata`: the metadata of every
  exposed operation, in manifest order.
- `Connection.AgentTools() ([]sdkgo.AgentTool, error)`: every exposed operation
  bound to the connection. It also works on a connection from
  `NewConnectionWithOperations`, such as a generated mock's, so a host can be
  tested without the provider.
- `Connection.Operations()` and `Connection.Reference()`: the operations and
  connection reference that the Step factories and agent tools use.

Each metadata value is generated from the manifest:

- `ToolName` is `metadata.name`, an underscore, and the operation ID in the
  snake case of the Python Step factory name, such as
  `hacker-news-daily_list_story_ids` for `listStoryIDs`.
- `Description`, `InputType`, and `InputSchema` are the same as in
  `dex-connector.json`.
- `IsApprovalRecommended` and `BranchOutcomes` come from the `agent` block, and
  `IsRetrySafe` from a Mutation's resolved `repeatOnUnknown` tier.
- From `sdkgo` v0.37.0, a Mutation's `RepeatOnUnknown` and `MaxSends` are its
  definition's own; a Query leaves them empty. A Go host sets one tool's send
  cap per call with `AgentTool.RunAttemptWithOptions(ctx, arguments,
  sdkgo.WithMaxSends(n))`, from 1 to 10, only for `limited`; it rejects any
  other value or tier before it runs the operation.
- `Branches` and `StepDefaults` are the operation definition's own.

The `sdkgo` constructors check the metadata against the operation definition
again.

A module that requires an earlier `sdkgo` gets no file, and its exposure reaches
only the Python and TypeScript packages. `connectorctl generate --check` and
`connectorctl validate` reject a leftover file there, or in a module whose
manifest no longer exposes an operation. Once a manifest exposes an operation,
both commands also reject a `go/go.mod` that replaces `sdkgo` or requires a
pseudo-version or prerelease of it, because the version gate cannot tell
whether such a module compiles the generated code.

To offer the tools from Go:

1. Raise the module's `sdkgo` requirement to v0.35.0 or later.
2. Regenerate.
3. Release the Go module as a minor version.

The file appears whenever a module that exposes operations raises its `sdkgo`
requirement to v0.35.0 or later, even if the raise was for another reason. That pull
request is a Go minor release too.

### Generated input schema

`connectorctl generate` writes these fields on every operation factory in
`dex-connector.json`, whether or not it has an `agent` block. Dex CLI accepts
them from 1.38.0 (`cli-v1.38.0`). An earlier `dexcli` rejects the unknown
`inputType` field, so analysis fails for any Python or TypeScript Flow that
imports a package carrying them:

```json
{
  "name": "new_create_refund_step",
  "kind": "mutation",
  "operationId": "createRefund",
  "inputType": "CreateRefundInput",
  "description": "Refund part or all of one Stripe PaymentIntent. Give the amount in the currency's minor unit, such as cents.",
  "agent": {
    "exposed": true,
    "approval": "recommended",
    "retry": "safe",
    "branches": { "defect": "rejected", "invalidResponse": "unknown", "providerRejected": "rejected", "uncertain": "unknown" }
  },
  "fields": { "...": "..." },
  "branches": [],
  "inputSchema": {
    "type": "object",
    "description": "CreateRefundInput contains one Stripe refund request.",
    "additionalProperties": false,
    "required": ["amount", "paymentIntentId"],
    "properties": {
      "amount": { "type": "integer", "description": "Amount is the positive refund amount in the currency's minor unit." },
      "metadata": { "type": "object", "additionalProperties": { "type": "string" }, "description": "..." },
      "paymentIntentId": { "type": "string", "description": "..." },
      "reason": { "type": "string", "enum": ["duplicate", "fraudulent", "requested_by_customer"], "description": "..." }
    }
  }
}
```

A host reads the file from the installed package. In Python it is package data,
read with `importlib.resources.files("dex_connectors.stripe").joinpath("dex-connector.json")`.
In TypeScript every package `exports` it as `./dex-connector.json`, so
`import manifest from "@superdurable/connector-stripe/dex-connector.json" with { type: "json" }`
works, and `connectorctl validate` rejects an `exports` map without that entry.

`inputType` is the public model name in that language: a class in the package's
`models` module for Python, and a type with a matching strict `<inputType>Schema`
validator exported from the package root for TypeScript. The `agent` block leaves out
`description`, because the factory's `description` already carries it.

`inputSchema` is a JSON Schema draft 2020-12 object. `internal/codegen/gomodel`
derives it from the same Go models that generate the Python and TypeScript
models, so both packages publish the same schema for an operation and no
hand-written schema exists. Go field comments become property descriptions, so
write them for a reader who has not seen the code.

| Go model | JSON Schema |
| --- | --- |
| `json` tag name | Property name. This is the Python `dex_json_name` and the TypeScript property |
| `omitempty` or `omitzero` | Not in `required`. This is the Python `dex_json_omit_default` |
| Nullable field with `connectorInputDefault:"null"` | The input may omit this property. The published schema declares a null default, and the TypeScript validator decodes omission as null. Go retains its existing JSON encoding. |
| No omission option or input default | In `required`, as the TypeScript validator requires. The value may be `null` when the type allows it |
| Struct | `additionalProperties: false`. The root is inline; other structs use `$defs` and `$ref`, which also carry recursion |
| Pointer, slice, or map without an omission option | `null` is allowed |
| `time.Time` | String with `format: date-time` |
| `[]byte` | String with `contentEncoding: base64` |
| Named string or integer with constants | `enum` of those constants. The language models accept other values, but a model should choose a known one |
| `string` with a `connectorEnum:"a,b"` tag | `enum` of those values. Use it when a provider accepts a fixed set but the public Go type must stay `string`. It changes only the schema: the language models keep a plain string, so the operation must still validate the value |
| `any` or `json.RawMessage` | The empty schema |

A required string may be blank in Go, so `required` says which keys must appear,
not which values are valid. The operation still validates its input.

## Credential refresh and minting

A host that keeps connections, such as a platform that shares one connection
between applications, refreshes and mints their access tokens itself. It runs
no connector code, so each method declares the token requests and how their
responses map into credentials. A method declares one of three grants:

- an `oauth2` method that maps a refresh token refreshes with it;
- an `apiKey` method with `clientCredentials` mints with the client
  credentials grant from its stored client ID and secret;
- a `serviceAccount` method with `serviceAccount.jwtBearer` mints with a
  signed JWT bearer assertion.

A method without one, such as a plain API key, keeps its credential as stored,
so a method whose credential expires must declare its grant. `auth.refreshable`
is true exactly when some method declares one, and a generated test fails when
a connector's credential refresh driver refreshes a method without a
declaration (see
[Credential refresh agreement](#credential-refresh-agreement)).

Every grant shares these rules:

- A response that carries an OAuth `error` member is a failure, whatever its
  HTTP status, because some providers report errors with HTTP 200.
- A failure below HTTP 500 whose code is in `terminalErrorCodes` means the
  stored grant can never succeed again: the connection needs reauthorization
  or new client or key material. Every other failure is retried.
- `credentialMappings` map the response into credential fields by dotted JSON
  path. A mapped value that the response omits keeps the stored one, so a
  provider that does not rotate its refresh token keeps it.
- `missingExpiry` decides what a successful token response without a positive
  `expires_in` means. `reject` (also the default) treats it as a retryable
  malformed response; `keep` stores it without an expiry; `{lifetime: 2h}`
  assigns one. Declare `reject` when matching a Go driver that requires expiry.
- `storedMissingExpiry` independently decides whether an existing access token
  without recorded expiry is refreshed: `keep` is the default, and `refresh`
  exchanges it before a provider request. Declare it on each refresh,
  client-credentials, or JWT-bearer grant to match the Go driver.
- `additionalParameters` are fixed, non-secret parameters added to every
  request. They cannot replace `grant_type`, `refresh_token`, `client_id`,
  `client_secret`, `assertion`, `client_assertion`, or
  `client_assertion_type`.
- `acceptedTokenTypes` lists successful `token_type` values, compared without
  case; it defaults to `Bearer`. `acceptsMissingTokenType: true` permits a
  successful response without that member. Declare these at the refresh level
  or on an individual refresh grant; client-credentials and JWT bearer grants
  declare their own token response rules.

[schema/testdata/token-grants.yaml](../schema/testdata/token-grants.yaml)
declares each grant.

### Refreshing an OAuth method

An `oauth2` method's `tokenEndpoint`, client credential fields, and
`credentialMappings` serve both the authorization code exchange and the
refresh. Two optional fields shape both requests:

- `tokenEndpointAuthMethod` presents the client: `client_secret_post`, the
  default, sends `client_id` and `client_secret` in the body;
  `client_secret_basic` sends them as HTTP Basic credentials. A connection
  without a client secret, which only a method with an optional client secret
  field can have, sends only `client_id`, as a PKCE public client. A connector
  whose connection owner chooses the method declares a
  [value source](#value-sources) instead, such as
  `{fromSetting: tokenEndpointAuthMethod}` naming an `enum` setting whose
  values are the two methods.
- `tokenRequestEncoding` is `form`, the default, or `json` for providers that
  document only JSON token requests.

A refresh posts `grant_type=refresh_token` and the stored refresh token. The
optional `refresh` block holds the rules of its response:

```yaml
oauth2:
  tokenEndpoint: https://login.example.com/token
  tokenEndpointAuthMethod: client_secret_basic
  tokenRequestEncoding: json
  clientIDCredential: client_id
  clientSecretCredential: client_secret
  scopes: [offline_access, files.read]
  credentialMappings:
    - {credential: access_token, source: access_token}
    - {credential: refresh_token, source: refresh_token}
    - {credential: instance_url, source: instance_url}
  refresh:
    terminalErrorCodes: [invalid_grant, invalid_client]
    missingExpiry: {lifetime: 2h}
    additionalParameters: {scope: offline_access files.read}
```

Without `refresh`, a method that maps `refresh_token` refreshes with
`terminalErrorCodes: [invalid_grant]`, `missingExpiry: reject`, and no
additional parameters.

The scopes of a refresh response follow RFC 6749 section 5.1:

- a response without `scope` (or a `scopes` array) keeps the granted scopes
  unchanged;
- a response that reports scopes that no longer cover the declared `scopes`
  needs reauthorization, as a terminal error code does. Providers that never
  report `offline_access` need not report it.

`refresh.requiredScopes` replaces the authorization scope set checked on a
refresh response when a provider reports only API scopes, as Gmail does.
Match this list to the Go driver's required set; authorization can request
optional picker scopes that a refreshed token need not retain.
`refresh.acceptedScopeSets` replaces that single required set with alternatives:
the returned scopes must contain every member of at least one listed set. For
example, YouTube read-only refresh accepts either `youtube.readonly` or the
broader `youtube` scope. An omitted response scope remains accepted unless
`exactScopes` is true. A JWT bearer grant may use `acceptedScopeSets` for its
response without changing the scopes signed into its assertion.
Do not combine `requiredScopes` with `acceptedScopeSets`. Scope sets are unique
regardless of their order.
Returned scopes are checked by default for refresh, client-credentials, and
JWT-bearer grants. Declare `responseScopes: ignore` on a refresh block or
minting grant only when its Go credential driver ignores reported scopes.
The generated agreement always sends a different reported scope to verify this
decision.
Use `scopeSeparators: whitespaceAndComma` on that grant when its Go driver
accepts comma-separated scope responses.
`refresh.responseScopeField: scopesArray` checks a provider's `scopes` JSON
array, as HubSpot does. Each array element is one scope name; a comma inside
an element is not a separator. `scopeResourcePrefix` removes a declared resource URI
from each returned scope, and `caseInsensitiveScopes` compares names without
case for Microsoft Graph. `scopeResourcePrefixCaseInsensitive` also removes
an uppercase prefix when the Go driver accepts it. `clientCredentials.scopeSeparators` applies the same
comma-aware parsing to client-credentials grants.
`refresh.expiryCap` limits a reported lifetime.
`refresh.tokenExchangeTimeout` declares the bound the Go driver applies on its
production token exchange path. Declare a positive Go duration of at most one
hour or `{fromSetting: requestTimeout}` naming a required or defaulted duration
configuration field. A sourced timeout uses the validated connection value.
The Go bound may come from a request context or from the driver's default
`http.Client.Timeout`; a caller-supplied Go client can override a default-client
timeout. Python and TypeScript always enforce the declared bound, including
when a caller supplies a client. `clientCredentials.tokenExchangeTimeout`
applies the same rule to client-credentials grants. A timeout is retryable.
When one timeout-capable token grant declares this bound, every OAuth refresh
and client-credentials grant in the connector must declare it. JWT bearer grants
cannot declare this field yet.
`accessTokenJWTExpiryFallback` reads the access token JWT `exp` for an undated
stored token and a response without `expires_in`; an unreadable or past claim
uses the declared fallback lifetime after refresh.
`refresh.refreshWhenCredentialBlank` checks a mapped credential along with the
access token. `responseURLValidation` declares the mapped URL credential,
accepted hosts or suffix, loopback policy, optional production default, and
whether a response is required. It validates returned and reused values before
storage; `refreshWhenInvalid` also renews an otherwise fresh credential.
`storedMissingExpiry: refreshIfRefreshTokenPresent` keeps an undated access
token when no stored refresh token can renew it.
For a configurable OAuth token endpoint, `oauth2.tokenEndpointNetworkPolicy:
privateNetworkHTTP` uses DNS-pinned SDK address checks and permits HTTP only
to loopback or private addresses; link-local addresses are refused.
`refresh.exactScopes: true` requires set equality, including a reported scope
value. An individual grant may override this with `exactScopes: true` or `false`. Choose these
rules from the provider's actual response and the Go refresh driver; grant
count never selects scope policy implicitly.
`refresh.scopeSeparators` controls both exact and all-scope checks. The default
`whitespace` splits on Unicode whitespace like Go `strings.Fields`; use
`whitespaceAndComma` when the Go driver accepts ASCII spaces and commas like
`oauthtoken.HasAllScopes`. `refresh.allowsPublicClient: true` permits a blank
client secret for a provider that supports public-client refresh; otherwise a
blank secret requires reauthorization before any token request.
The generated Go agreement tests replay changed scope responses when a refresh
explicitly declares `requiredScopes`, `exactScopes`, or `scopeSeparators`.
Every checked grant also replays a comma-separated response and a response
missing each required scope, including the default whitespace policy.
Authorization scopes alone do not establish that a provider reports scopes on
refresh or that an existing Go driver checks them.

A method that stores several refresh tokens, such as a bot token and a user
token, lists one grant for each, and the grants refresh independently:

- each grant's response sets the expiry of the tokens it maps;
- a host refreshes a grant when that grant's own token nears expiry, never
  because another grant does, since every needless rotation of a single-use
  refresh token widens the window in which a lost response loses the token;
- a grant whose refresh token is blank is skipped;
- the connection reports the earliest expiry of its tokens.

A grant with `grantedScopes: userScopes` checks the scopes its response reports
against `userScopes` instead of `scopes`:

```yaml
refresh:
  grants:
    - refreshTokenCredential: bot_refresh_token
      credentialMappings:
        - {credential: bot_token, source: access_token}
        - {credential: bot_refresh_token, source: refresh_token}
    - refreshTokenCredential: user_refresh_token
      grantedScopes: userScopes
      credentialMappings:
        - {credential: user_token, source: access_token}
        - {credential: user_refresh_token, source: refresh_token}
```

### Minting with client credentials

An `apiKey` method whose access token comes from the OAuth client credentials
grant declares `clientCredentials`. It posts `grant_type=client_credentials`
and the space-separated `scopes`, and presents the client as
`tokenEndpointAuthMethod` says. `terminalErrorCodes` defaults to
`[invalid_client]`.

```yaml
clientCredentials:
  tokenEndpoint: {template: "https://login.example.com/{tenant_id}/token"}
  clientIDCredential: client_id
  clientSecretCredential: client_secret
  scopes: [https://api.example.com/.default]
  credentialMappings:
    - {credential: access_token, source: access_token}
  terminalErrorCodes: [invalid_client, unauthorized_client]
```

### Minting with a JWT bearer assertion

A `serviceAccount` method declares `serviceAccount.jwtBearer`. The host signs
an RS256 assertion (RFC 7523) with `privateKey`, sets `iss`, `sub` (when
`subject` is declared), `aud`, `iat`, `exp` after `lifetime`, and the
space-separated `scope` claim (when `scopes` is declared), and posts it as
`grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer` to `tokenEndpoint`
without client authentication. `credentialCopies` set credential fields from
other credential fields after each mint. `terminalErrorCodes` defaults to
`[invalid_grant]`.
`subjectValidation: goMailAddress` trims Go Unicode whitespace and requires
the delegated `sub` to equal the bare address returned by Go
`mail.ParseAddress`. A bad subject requires reauthorization before any token
request. Declare it only when the Go refresh driver applies that rule.
`trimSpaceSources` names JWT assertion credential fields that the Go driver
trims before signing; a blank result requires reauthorization.

```yaml
serviceAccount:
  jwtBearer:
    keyCredential: service_account_key
    privateKey: {fromKey: private_key}
    issuer: {fromKey: client_email}
    subject: {fromCredential: delegated_user}
    audience: {fromKey: token_uri}
    tokenEndpoint: {fromKey: token_uri}
    scopes: [https://api.example.com/mail.read]
    lifetime: 1h
    credentialMappings:
      - {credential: access_token, source: access_token}
    credentialCopies:
      - {credential: primary_email, fromCredential: delegated_user}
```

### Host-kept credentials

A host that keeps a shared connection keeps the credential fields that only
its token requests use, and serves the credential to applications without
them, so code that an application runs can never refresh or mint the shared
credential or rotate a single-use refresh token away from the other
applications. The fields follow from the declarations, with no field of their
own:

- an `oauth2` method's `clientSecretCredential`, every `refresh.grants`
  `refreshTokenCredential`, and every field that a credential mapping of the
  method or of a grant fills from a `refresh_token` member, such as
  `refresh_token` or `authed_user.refresh_token`;
- a `clientCredentials` grant's `clientSecretCredential`;
- a `serviceAccount.jwtBearer` grant's `keyCredential` and the field that its
  `privateKey` names with `{fromCredential}`.

A `jwtBearer` `privateKey` is therefore `{fromKey}` or `{fromCredential}` of a
`secretString` field, without `values`, and no `credentialCopies` entry copies
a host-kept field. `schema.HostKeptCredentials` implements the rule, and each
release lists the result as `hostKeptCredentials` for every method under
`authMethods` in `connector-release.json`, which a host reads instead of
deriving the fields again. The host-kept credentials of a method are part of
the [connection contract](versioning-and-releases.md#connection-compatibility).

For a connector whose host keeps some field, `connectorctl generate` adds
`UnmarshalSharedCredential` to the generated `Credentials`. The Connector SDK
decodes a shared entry's credential with it (see
[Shared connections](../sdkgo/projectconfig/README.md#host-kept-secrets)). It
requires every field that `Validate` requires except the host-kept ones, and
the access token that a `clientCredentials` or `jwtBearer` grant mints, because
an application of a shared connection cannot mint it. It accepts host-kept
fields that a broker still sends.

The generated `zz_generated_shared_credential_test.go` checks the connector:

- each method's sample credential decodes without its host-kept fields and with
  them, `Validate` still requires a required host-kept field, and every other
  required field stays required;
- it type-checks every non-test package of the connector module and fails when
  code passes a value that holds `Credentials` to `reflect`, `fmt`, `log`,
  `log/slog`, or an encoding package, or reads a host-kept field of
  `Credentials` anywhere except these three places:
  - the generated codec in `zz_generated_connector.go`;
  - the `CredentialRefreshDriver` methods `Refresh` and `RefreshRequired`;
  - the unexported functions and methods of the connector's root package that
    `Refresh` or `RefreshRequired` use, directly or through each other.

A shared entry never calls either driver method, so with these checks an
application of a shared connection calls its provider with the access token
alone. `go test` of the connector runs the test, and `connectorctl generate
--check` keeps it current.

### Value sources

`tokenEndpointAuthMethod`, `tokenEndpoint` of `clientCredentials`, and every
`jwtBearer` value except the lists name where a host finds the value. They
share one value source type with the OAuth endpoints and `scopes` of
[Endpoints and scopes from connection settings](#endpoints-and-scopes-from-connection-settings).
Every `oauth2` field (the endpoints, `scopes`, `tokenEndpointAuthMethod`, the OIDC
endpoints and the credential derivation endpoints) accepts only a literal or
`{fromSetting}`, without `values`, because those are the forms hosts read; the
other forms below belong to `clientCredentials` and `jwtBearer`. Each is one of:

- a literal string;
- `{fromCredential: <field>}`, a credential field of the method;
- `{fromSetting: <field>}`, a `spec.configuration` field or one of the
  method's `configuration.fields`; for an endpoint, a required `url` field;
- `{fromKey: <member>}`, a top-level string member of the JSON key in
  `keyCredential`;
- `{template: "https://host/path/{name}"}`, whose placeholders each name a
  credential field or setting. The host inserts each value path-escaped, and
  the scheme and host are fixed.

A template may declare `templateValueRules` keyed by placeholder. Each rule
applies `trimSpace` using Go Unicode whitespace, checks `maxBytes` against the
UTF-8 value, rejects any case-insensitive `reject` entry, and requires a full
match against at least one anchored `patterns` expression when listed. The
accepted value is then `lowercase`d when requested and path-escaped. Invalid
values require reauthorization before a token request. Use explicit rules for
provider tenant identifiers instead of relying on URL escaping to make them
valid. Patterns must have one outer `^(?:...)$` group, with every alternation
inside it, and use syntax shared by Go RE2,
JavaScript, and Python. Inline flags such as `(?i)`, named groups, Unicode
properties, Go-specific escapes, and POSIX character classes are invalid.
Character classes `\d`, `\w`, and `\s` have ASCII semantics; Python consumers
must compile patterns with ASCII mode.
Set `refresh.trimClientID` or `clientCredentials.trimClientID` only when the Go
driver trims the client ID in its token request; it leaves the stored value intact.

`values` translates the value of `fromCredential`, `fromSetting`, or `fromKey`,
such as a login environment into its server; the key `""` translates a blank
value, and an untranslated value cannot be resolved:

```yaml
audience:
  fromCredential: login_environment
  values: {"": https://login.example.com, production: https://login.example.com, sandbox: https://test.example.com}
```

A `tokenEndpointAuthMethod` source is not a template, and every value it can
resolve to, a literal, a translation, or the values of the `enum` field or
setting it names, is `client_secret_post` or `client_secret_basic`. A literal
or translated token endpoint is an absolute HTTPS URL. A host checks
an endpoint that it reads from a credential, setting, or key before it sends a
secret there. Release metadata writes a literal as a JSON string, every other
source as an object, and `missingExpiry` as `"reject"`, `"keep"`, or `{"lifetime": "2h"}`.

### Credential refresh agreement

A connector keeps its hand-written `CredentialRefreshDriver` for applications
that refresh in process, so its declarations and its driver must agree.
`connectorctl generate` writes `zz_generated_credential_refresh_test.go` beside
every manifest that declares a grant. The test runs the driver against a stub
token endpoint, through the HTTP client it passes to
`NewCredentialRefreshDriver`, and for every declared grant checks that:

- the driver sends one request to the declared token endpoint, with the
  declared encoding, client authentication, grant parameters, additional
  parameters, and, for a JWT bearer grant, an assertion signed by the stored
  key with the declared claims;
- a successful response changes exactly the credentials that
  `credentialMappings` and `credentialCopies` name, and the expiry follows
  `expires_in`;
- a response without `refresh_token` keeps the stored refresh token;
- an error code is terminal exactly when the grant declares it, among the
  declared codes and the common RFC 6749 and provider codes;
- a response without `expires_in` takes the declared `missingExpiry`
  lifetime, or, for `keep`, never needs reauthorization;
- a connection without its optional client secret sends a public client
  request, or the driver refuses it with a reauthorization error.

It also checks that, for a method that declares no grant, the driver's
`RefreshRequired` is false with no expiry and with a past one, and `Refresh`
sends no token request, so a minting method cannot drop its declaration
unnoticed. `go test` of the connector runs it in pull requests, before
a release, and before a release candidate, and `connectorctl generate --check`
fails when it is stale.

A driver may check more than the declarations, such as the scopes a response
reports or a provider-owned API domain. When such a check rejects the test's
sample values, `testdata/credential-refresh-samples.json` overrides them for
every grant (`"*"`), a method (its ID, or `spec.auth`), or one grant (the test
case name, such as `"spec.auth refresh bot_refresh_token"`):

```json
{"*": {"response": {"api_domain": "https://example.pipedrive.com"}}}
```

A driver whose constructor takes a connection setting that a declaration reads
gets it from `newCredentialRefreshDriverWithSettings(httpClient, settings)`,
which the connector writes in a test file of its external test package.

`connectorctl generate` also writes Python `_generated/refresh.py`, TypeScript
`src/generated/refresh.ts`, language-neutral agreement cases, and agreement
tests for every declared language package with token grants. Generation checks
for missing tests and cases. The replay checks complete token requests,
client authentication, JWT claims and signature, credential updates, token types,
scope rejection, response expiry policy, stored missing expiry, retained refresh
tokens, and declared and undeclared token errors. The declarations and credential
field maps feed `ManifestCredentialRefreshDriver` in each SDK. Generated private and shared credential decoders
must both be passed to a project credential provider so a shared connection
can omit only fields its host keeps.

### Porting an OAuth connector to Python or TypeScript

1. Confirm the Go driver and manifest agree on token types, missing token type,
   scope policy, response mapping, and terminal error codes. Add declarations
   before changing the language driver.
2. Generate the language package with Python Connector SDK 0.6.0 or later or
   TypeScript Connector SDK 0.6.0 or later when `responseScopes` is used.
   `storedMissingExpiry` requires SDK 0.4.0 or later, and `acceptedScopeSets`
   requires SDK 0.5.0 or later.
   Python `_generated/connection.py` binds
   private and shared decoders, credential encoding, durable project refresh,
   and `ManifestCredentialRefreshDriver` to `new_project_connection`. A Python
   client calls the source's `resolve` before provider dispatch and
   `resolve_after_rejection` once after an HTTP 401. TypeScript ports bind the
   generated decoders and authorization declaration at their project adapter.
3. Run the generated agreement cases, provider conformance, package suite, and
   runnable Dex example. Keep a small connector adapter for provider-specific
   validation that the manifest cannot express. Monday's Go driver derives
   expiry from JWT `exp`; leave it on its existing path until both language
   drivers support that rule.

## Studio setup bundle

A connector with a provider-specific setup experience declares `spec.studio`:

```yaml
studio:
  setup:
    entrypoint: index.html
    hostApiRange: ">=0.2.0 <0.3.0"
    backendCapabilities: [oauth.connection.manage, use.configuration.write, slack.channels-list]
    mockScenarios: [not-configured, connected, revoked]
    icon: icon.svg
  commands:
    - id: listChannels
      capability: slack.channels-list
      request:
        method: GET
        url: https://slack.com/api/conversations.list
        credential: {field: bot_token, scheme: bearer}
        fixedQuery: {exclude_archived: "true", limit: "200"}
        parameters:
          - {name: cursor, location: query, target: cursor}
  units:
    - id: channelPicker
      goName: ChannelPicker
      description: Select one Slack channel.
      backendCapabilities: [slack.channels-list]
      outputs:
        - {name: channelId, goName: ChannelID, type: string}
```

The UI build output must contain the entrypoint and icon. Release automation
packages regular files only, enforces file-count and expanded-size limits, and
creates a deterministic tarball. Connector UI runs in a sandbox iframe and may
request only the listed Host API capabilities. It must never receive or render
credential values.

`studio.commands` is a release-owned allowlist for provider reads used by the
setup bundle. The iframe invokes every entry through the single
`provider.command.execute` Host API command. Dex injects the named secret,
allows only declared path/query parameters, bounds the JSON response, and never
returns credential material. Provider pagination, response projection, and
filtering remain connector UI code; Dex Web does not implement any provider's
resource semantics. Studio commands support HTTPS `GET`, fixed query values,
fixed headers, explicit path or query parameters, and two credential schemes:

- `bearer` sends `Authorization: Bearer <secret>`.
- `header` sends the raw secret in the header that `credential.header` names,
  such as `x-goog-api-key` for Gemini or `x-api-key` for Anthropic. Only this
  scheme declares `header`.

`fixedHeaders` maps non-secret header names to values that Dex sends with
every request, such as a provider API version. Secrets belong only in the
credential field.

```yaml
commands:
  - id: listModels
    capability: anthropic.models-list
    request:
      method: GET
      url: https://api.anthropic.com/v1/models
      credential: {field: api_key, scheme: header, header: x-api-key}
      fixedHeaders: {anthropic-version: "2023-06-01"}
```

`credential.header` and every `fixedHeaders` name must be an RFC 7230 token.
Names compare case-insensitively, and `_` matches `-`, because CGI-style
servers merge the two. Validation rejects these names because the broker, the
HTTP transport, or intermediaries own them:

- `Authorization`. Use the `bearer` scheme.
- `Accept`, which Dex sets.
- `Host`, `Content-Length`, `Transfer-Encoding`, `Connection`, `Keep-Alive`,
  `TE`, `Trailer`, `Upgrade`, and every `Proxy-*` name.
- `Cookie`, `Set-Cookie`, `Origin`, `Referer`, `Forwarded`, and every
  `X-Forwarded-*` name.
- `X-HTTP-Method`, `X-HTTP-Method-Override`, and `X-Method-Override`, which
  could turn the `GET` into another method.

`fixedHeaders` names must be unique under the same comparison and cannot
repeat the credential header. Each value is 1 to 256 printable ASCII characters
(`0x20`-`0x7E`) without leading or trailing spaces. Dex Web rejects a command
whose fixed header value contains the credential value before it sends the
request.

Dex Web `cli-v0.13.8` and earlier ignore `credential.header` and
`fixedHeaders` when they load release metadata. They reject every scheme other
than `bearer` before sending a request. They run a command that declares
`fixedHeaders` without those headers, so the provider may reject it. Connector
UI must handle either failure like any other command error. `ModelPicker` in
`@superdurable/dex-connectors-react` then offers manual model ID entry.

`studio.units` is the release-owned catalog of small UI components. It does
not decide which operations or Triggers display a unit. A Flow composes unit
instances in each generated Step or Trigger binding config and maps named ports
to its own configuration object with JSON Pointers. Unit IDs and port names are
generated as Go constants so Flow code does not repeat release-owned strings.
The public Connector catalog publishes each unit ID and description so the
GitHub Pages directory can display and search available UI units.

The same bundle entrypoint renders either the connection surface or exactly one
configuration unit, as selected by Connector Studio Host API 0.2. Connection
authorization stays connector-wide. Unit values are isolated by Flow type and
Step type for operations, or by Flow type and binding name for Triggers.

A bundle renders markup; Dex Web owns how it looks. Build the UI from
`StudioSurface`, `StudioHeader`, `StudioField`, `StudioButton`, and
`StudioNotice` in `@superdurable/dex-connectors-react`, give any other element
only classes from `connectorStudioClassNames`, and call
`applyConnectorStudioTheme(ready)` for every host ready message. An LLM
connector that uses `mountModelPickerBundle` gets both. The package README
lists the markup each class expects.

The theme call writes the Studio stylesheet the host sends in the ready
message and then applies the validated `themeTokens`, so a Dex Web restyle
reaches released bundles without a connector release. The package is inlined
when the bundle is built, and its compiled copy of the stylesheet is the
fallback: the bundle keeps it under a host that sends no stylesheet or one
that does not style every class the bundle knows. A bundle that hard-codes its
own styles or classes would not follow a Dex Web restyle. With the shared
classes, only new markup, such as a new component or class, needs a connector
release.

The UI links `sdk/react` with a `file:` dependency, and that package has its own
React installed. Set `resolve.dedupe: ["react", "react-dom"]` in the UI's
`vite.config.ts`. Without it, Vite inlines two copies of React, the shared
client's hooks run without a renderer, and the frame stays blank.

`script/studio_bundle_theme_check.py` enforces these rules in CI and
`make check`. It reads the non-test files under `connectors/**/ui/src` and
fails when one of them:

- creates, renders, or reaches into a `<style>` or `<link>` element, or edits
  the shared theme's `<style>` element;
- constructs or edits a stylesheet, or imports or loads a CSS file;
- sets a JSX `style` prop, writes `element.style` or `cssText`, or sets a
  `style` attribute;
- renders a class outside `connectorStudioClassNames` through a JSX
  `className` attribute or a `className` object property, such as
  `createElement` props or a JSX spread; computes a `className` instead of
  writing a string literal; or sets classes through `className`, `classList`,
  or a `class` attribute in the DOM;
- writes raw HTML, for example through `innerHTML`; or
- calls `applyConnectorStudioTheme` anywhere but inside a React effect that
  passes it the host ready message and lists that message as a dependency.

It also fails when `ui/index.html` declares or links a stylesheet, sets an
inline style, or uses a class outside the contract, when no non-test source
file calls `applyConnectorStudioTheme` or `mountModelPickerBundle` imported
from the package or from a local module that re-exports it, or when the Vite
config does not dedupe `react` and `react-dom`. A `<style>` mentioned only in a
comment or in string text does not count on its own.

## Connector mocks

An operation may declare maintained mock outcomes that applications use in
their tests instead of the provider. A manifest with any `mocks` generates a
mock package beside the connector, named after the Go package with a `mock`
suffix, such as `llm/llmmock`. The catalog lists the mocks and the package's
import path as `mocks` and `mockPackage`. Connector maintainers write the
mocks; adding one is a minor change, changing its data a patch, and renaming
or removing one a breaking change.

An operation can declare `mockChecks` to run connector-owned checks on its
generated mock. `requestFunction` names an exported function in the connector
package with signature `func(Input) *sdkgo.Failure`. A non-nil Failure selects
`defect` with its kind and message, and the mock fills empty Provider and
Operation fields. It is a rejected application request, so it does not fail
the test or consume a scripted answer. `answer` names a declared
`branch` and an exported `function` with signature `func(Input, Output) error`.
That function runs only for answers on that branch, whether a scripted case or
the default produced them. An error reports an answer mismatch with
`t.Errorf`, naming the default or a scripted case, and selects `defect`. A
request function whose Failure is invalid, such as one with an empty kind or
message, also fails the test. Keep both functions free of provider calls and
secret-bearing error text. An operation takes one request function and one
answer branch, and only an operation that declares `mocks` can declare
`mockChecks`, because the generated mock package is the only place the checks
run; `connectorctl validate` rejects `mockChecks` without `mocks`. For example:

```yaml
      mockChecks:
        requestFunction: ValidateGenerateTextRequest
        answer: {branch: generated, function: ValidateGenerateTextAnswer}
```

Operations without `mockChecks` retain the existing generated code and mock
behavior. Use the real connector's provider-independent request and response
checks where available; model and wire-format checks remain with the real
operation. For text generation, `textgen.ValidatePortableRequest` checks the
input, while a connector answer function can return the error from
`textgen.ExtractStructuredAnswer(request, response.Text)`.

The fixture in
[`schema/testdata/mocks.yaml`](../schema/testdata/mocks.yaml) declares one
mock of each shape:

```yaml
      mocks:
        - name: gear
          branch: found
          description: A widget with every field set.
          default: true
          output: {id: w-1, name: Gear, createdAt: "2026-01-02T03:04:05Z", tags: [metal, "007"]}
        - name: missing
          branch: notFound
          description: The provider reports no such widget.
          failure: {kind: NOT_FOUND, message: The widget does not exist.}
        - name: invalidID
          branch: defect
          description: The widget ID is empty.
          failure: {kind: VALIDATION, message: The widget ID is required.}
        - name: throttled
          description: The provider throttles the read once.
          retry: {failure: {kind: RATE_LIMIT, message: Too many requests.}, after: 2s}
```

- A branch mock names a declared `branch` and an `output`, a `failure`, or
  both. A paginated query's branch mock may use `pages` instead of `output`.
- A `retry` mock asks Dex to retry the Step, after `after` when it is set.
- An `uncertain` mock represents a write that may have reached the provider,
  cannot be repeated safely, and cannot be confirmed by read-back. A transport
  failure before the request left the process, a 429, or a 503 returns Retry;
  exhausted retries fail the Flow. Only a mutation declaring `uncertain` can
  mock it.
- A `failure` names a Connector SDK failure kind, such as `NOT_FOUND`, and a
  safe message. The mock fills the provider and operation.
- `default: true` marks the mock that answers every call a test does not
  script. Every operation has exactly one default, selecting a required
  happy-path branch without a failure. An unscripted Mutation call uses that
  answer instead of failing the test. `Strict()` catches unscripted extra calls;
  it cannot detect a missing call. Assert `Calls()` in every Mutation test to
  detect missing calls and verify the count, each input, and each branch.
- Outputs are YAML written as the operation output's JSON. Quote a string
  that YAML would read as a number, a boolean, or a date, such as `"007"`.

A listing query declares `pagination` with the JSON field names of the input's
cursor and the output's next cursor. Its pages chain through that cursor: each
page but the last names a distinct next cursor, and the last ends the listing
with an empty or zero one. The generated mock answers an input without a
cursor with the first page and an input whose cursor equals page `k`'s next
cursor with page `k+1`. When the pages name one-based page numbers, an input
page `n` gets page `n`, so an explicit page `1` also gets the first page:

```yaml
      pagination: {inputField: page, nextField: nextPage}
      mocks:
        - name: threePages
          branch: listed
          description: Three unordered pages with a duplicate across a page boundary and an archived widget.
          default: true
          pages:
            - {widgets: [{id: w-3, name: Spring}, {id: w-1, name: Gear}], nextPage: 2}
            - {widgets: [{id: w-1, name: Gear}, {id: w-9, name: Archived, tags: [archived]}], nextPage: 3}
            - {widgets: [], nextPage: 0}
```

Write defaults that keep a weak application test from passing: a paginated
default serves at least three pages, and when the provider documents no order
its items are unordered, include a duplicate across a page boundary, and
include items the application is expected to filter out.

Maintain one default mock per operation with a realistic happy-path answer,
plus one mock for each definite business-outcome branch an application may
wire. Transient failures, `defect`, and `uncertain` need no mock. Additional
cases may illustrate a specific application requirement.

Once a connector declares mocks, `connectorctl validate` requires exactly one
default on a required branch of every Query and Mutation. Optional-branch mocks
remain allowed. Every manifest load also checks each mock's shape, names,
failure kinds, retry delays, and page chain. The generated
`zz_generated_mock_test.go` strictly decodes every output into the connector's
Go type and, when the type has a `Validate() error` method, runs it; `go test`
in the connector module runs that test.

`connectorctl mocks scaffold connector.yaml` appends a default for each
operation without one and a failure mock for each optional branch other than
`defect` and `uncertain` that has none. The default contains an output
placeholder, or three placeholder pages for a paginated Query. The pages'
cursor placeholders follow the type that the output's Go struct declares for
the cursor field in the active Go files beside the manifest: a string cursor
gets strings and a number cursor gets numbers. The command rejects a cursor
with the `json:",string"` option because `CursorPageNumber` cannot page it;
remove the option before scaffolding. The command stops without editing the
manifest when it cannot read the type or finds duplicate active declarations;
then write the paginated default by hand.
Replace the placeholders with realistic answers before committing; they decode
strictly into the output type but need not pass its
`Validate` method. The command edits only the lines it inserts, reports the
placeholders, and adds nothing on a second run. Review the scaffolded failure
kinds and messages before committing them.

The generated package exposes `New(t, connectionName)`, `Connection()` for
the connector's Step factories, one scripting accessor per operation, a
constructor per branch and per manifest mock, `<Operation>Retry`, and
`<Operation>Default`. A connector with mocks shows its use in its
`examples/` tree. Scripting and case semantics belong to
[`sdkgo/connectormock`](../sdkgo/README.md#connector-mocks).

# Cross-language connector conformance

PostgreSQL, MySQL, MongoDB, SQL Server, and Email use the reviewed native wire protocol
exemptions in [`conformance/exemptions.yaml`](../conformance/exemptions.yaml).
Their Python and TypeScript packages use native protocols, so HTTP replay does
not apply. Require unit coverage for Go-tested branches, Retry, uncertainty,
and protocol-error classification, plus real protocol integration tests in CI
service containers. Database ports follow Go connector live-test setup and
scenarios when available. MongoDB ports use the CI `mongo:7.0` service
through `MONGODB_CONNECTOR_TEST_URI`. Email ports mirror the Go connector's in-process
`internal/mailtest` tests, including `send_message_test.go` and
`search_messages_test.go`, and use the GreenMail `EMAIL_CONNECTOR_TEST_*`
variables in CI. GreenMail lacks STARTTLS, so protocol unit fakes cover that
path.
Developers do not run Docker locally. See
[`conformance/connectors/README.md`](../conformance/connectors/README.md#native-wire-protocol-exemptions).

Python, TypeScript, Java, and Rust connector packages replay the Go-verified provider
[scenarios](../conformance/connectors/README.md). Create
`conformance/connectors/<directory>/scenarios.json` with every Go-tested branch,
retry, duplicate-safety path, read-back outcome, and uncertainty path. Author
only scenario inputs, optional prior state and attempt count, and ordered provider
responses or transport failures. From the connector's `go/` directory, run
`CONNECTOR_CONFORMANCE_MODE=record GOWORK=off go test . -run '^TestConnectorConformance$' -count=1`.
The Go test writes the complete expected method, path, query, form, full JSON or
decoded Gmail MIME body, connector-sent headers, production idempotency key,
intermediate and final decisions, request count, and canonical Go-marshaled output.
For output fields present in JSON, nil Go slices and maps record as `[]` and `{}`
at every nesting depth, matching generated Python and TypeScript empty collection
defaults. Byte slices, including `json.RawMessage`, and types implementing
`json.Marshaler` keep their exact JSON representation. `omitempty` and
`omitzero` fields remain omitted; all other output values still compare exactly.
Recorded outputs retain the full precision of JSON integers, including 64-bit identifiers and counters.
Commit its recording; do not hand-edit expectations. Keep credentials inert.

CI runs Go in verify mode and requires the committed recording to match exactly.
It rejects `pending`, requires the union of inputs to set every Go operation
`Input` field to a nonzero value, and requires an exact output for every
non-retry branch and every declared branch, except a
[retired branch](#retired-branches) and the `uncertain` and `invalidResponse`
branches of a `safe` Mutation, which may be unreachable. A scenario that
selects a retired branch fails. Each operation needs separate 429
and 5xx Retry scenarios whose classified status is the first exchange of the
final attempt, plus a transport-failure scenario. Operations declaring
uncertainty need an uncertainty scenario unless the operation is `safe` or
its `uncertain` branch is retired. The language runners compare the
complete recorded requests and exact outputs through their production Dex SDK
codecs, and derive mutation idempotency keys through their production SDK paths.
Other recovery paths remain a review requirement.
For HTTP multipart/form-data, multipart/mixed, and multipart/related, recordings
keep ordered part headers and bytes while ignoring the random outer boundary.
For native form-data Query tests, Java's `QueryScenarios` compares recorded
parts automatically. Rust connectors can use `multipart_form::assert_parts`
with the HTTP query runner’s `replay_with_content_check`. The Chinaz tests
show how to check the form alongside the request method, URL, and outer headers.
When a connector generates a random request value, keep production entropy from
`crypto/rand` and inject the shared synthetic SHA-256 counter stream only in its
Go conformance adapter. Declare `randomSeed` and `randomRequestFields` in each
affected scenario. The seed must start `SYNTHETIC_CONFORMANCE_`; the fields are
simple JSON pointers. Go record mode replaces those strings with SHA-256 digest
descriptors, and all runners hash the actual value before exact body comparison.
Python and TypeScript adapters can use `SyntheticRandomSource` and its Go-compatible
bounded integer method to reproduce the Go byte stream and `crypto/rand.Int` draws.
See the [conformance contract](../conformance/connectors/README.md) for the stream
format and secret-safe recording rules.

Keep the language runners in `conformance/runners/`, outside published packages.
Connector language package tests use the shared runners and only
map operations to typed inputs and construct a client. The connector's Go test
is generated from `conformance_adapter_test.go` by `connectorctl generate`;
`generate --check` catches drift. Run `make test-connector-conformance
CONNECTOR_DIRECTORY=connectors/<directory>` after editing the fixture. CI also
mutates classification, output including a wrong nonempty list, exchange, optional query, form, MIME, production
idempotency key, read 5xx, and rejected pending cases to prove
every applicable runner fails. Every language package requires
fixtures unless `conformance/exemptions.yaml` exempts its connector. The shared matcher fixture checks missing, empty, repeated,
JSON array, and decoded MIME request fields.
Existing runnable examples remain the end-to-end verification path.
