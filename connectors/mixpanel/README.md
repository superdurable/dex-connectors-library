# Mixpanel connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/mixpanel/go@v0.3.0`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/mixpanel`.

Mixpanel event import and bounded raw export for Dex. The connector uses the public REST APIs with a static service-account username and secret through HTTP Basic authentication.

| Operation | Endpoint | Happy branch |
| --- | --- | --- |
| `trackEvent` | `POST /import?strict=1&project_id=...` | `imported` after one valid event is accepted |
| `exportEvents` | `GET /api/2.0/export` with date and limit parameters | `exported` with a bounded JSONL batch |
| `queryProfiles` | `POST /api/query/engage` with one distinct ID | `queried` with matching identities only |
| `listSavedCohorts` | `POST /api/query/cohorts/list` | `listed` with bounded cohort ID, name, and count |

`trackEvent` fixes event name, `distinct_id`, and Unix-second `time` in the operation input. It derives a UUID-shaped, 36-byte `$insert_id` from Dex's stable call ID. All four deduplication fields therefore remain identical on retries. Mixpanel applies query-time deduplication to that tuple. Raw exports can still contain duplicate ingested rows; the export operation intentionally returns raw events and does not claim deduplication. It strips arbitrary event properties from Flow output, retaining only event name, distinct ID, time, and insert ID.

The [Java package](java/README.md) and [Rust crate](rust/README.md) each implement all four operations, including the stable `$insert_id` for imports and signed 64-bit event times and cohort IDs.

The Python package is [`dex-connector-mixpanel`](python/README.md), imported as
`dex_connectors.mixpanel`. Its Worker serves event import, [raw event export](python/examples/export_events/flow.py), [profile query](python/examples/profile_query/flow.py), and [saved cohort list](python/examples/saved_cohorts/flow.py) Flows.

The TypeScript package is [`@superdurable/connector-mixpanel`](typescript/README.md). Its [example Worker](typescript/examples/event-track/) also serves [raw event exports](typescript/examples/event-export/flow.ts), [profile queries](typescript/examples/profile-query/flow.ts) and [saved cohort lists](typescript/examples/saved-cohorts/flow.ts).

## Authorization

Sign in at [Mixpanel Organization Settings](https://mixpanel.com/settings/org/), open **Service Accounts**, and choose **Create Service Account** with Owner or Admin access to the project. Copy the generated username into the secret `service_account_username` field and the secret shown once into `service_account_secret`. Open [Project Settings > Overview](https://mixpanel.com/settings/project/) and enter its positive numeric Project ID in `projectId`; blank cannot authenticate. Both service-account fields are sent only in the Basic authorization header; the non-secret project ID is a query parameter. Leave `baseUrl`, `exportBaseUrl`, `queryBaseUrl`, `timeout`, and `maxResponseBytes` blank for their displayed US defaults. For EU or India residency, set the ingestion, export and query host fields to the provider's matching regional endpoints.

## Failure behavior

The `queryBaseUrl` field defaults to the US Query API; select Mixpanel's documented regional host for EU or India projects.

Profile and group-profile writes need a Mixpanel project token that the existing service-account connection does not collect. Those writes are deferred to a connection migration; event import remains the supported write path.

| Condition | Route |
| --- | --- |
| Strict import confirms one event or export returns valid JSONL | `imported` or `exported` |
| Definite provider rejection; for `trackEvent` only HTTP 400, 401, 403, 404, 411, 413, 414, 415, or 422 | `providerRejected` |
| Malformed or oversized export response | `invalidResponse` |
| Invalid input, unusable or malformed stored credentials, reauthorization, or an absent, unselected, or broker-refused connection | `defect` |
| Any other credential read failure, such as a broker outage | Retry |
| Transport failure, 408, 409, 429, or 5xx; for `trackEvent` (declared `repeatOnUnknown: safe`), also any other status and a malformed or oversized confirmation | Retry with Dex's default one-hour budget |

Only the happy branch is wired in the [event track example](go/examples/event-track). Optional branches fail its Flow. There is no `uncertain` branch because Mixpanel deduplicates the stable event tuple in queries.

## Mocks

The generated `mixpanelmock` defaults accept a Meridian signup event and return a raw export row for that event. The example's mock-backed real-Dex test checks the imported event's distinct ID.

## Sources and verification

- [Import Events](https://docs.mixpanel.com/reference/import-events) documents POST, Basic auth, project ID, strict validation, JSON request and response, required event fields, and `$insert_id` constraints.
- [Download Data](https://docs.mixpanel.com/reference/raw-event-export) documents GET export, date and limit inputs, and JSONL output.
- [Export authentication](https://docs.mixpanel.com/reference/raw-data-export-api-authentication) documents service-account authentication with `project_id`.
- [Event Deduplication](https://docs.mixpanel.com/reference/event-deduplication) documents the four-field deduplication tuple and raw-export duplicate behavior.
- [Service Accounts](https://docs.mixpanel.com/reference/service-accounts) documents creation and Basic authentication.
- [Query Profiles](https://docs.mixpanel.com/reference/engage-query) and [List Saved Cohorts](https://docs.mixpanel.com/reference/cohorts-list) document the service-account Query API endpoints.
- [Ingestion authentication](https://docs.mixpanel.com/reference/ingestion-api-authentication) documents project-token requirements for profile writes.

Live Mixpanel service-account authorization, import, and export remain unverified. CI runs the mock-backed real-Dex test. The coordinator approved static service-account Basic credentials for this connector.
