# Klaviyo connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/klaviyo/go@v0.3.0` after release.

Moved from `github.com/superdurable/dex-connectors-library/connectors/klaviyo`.

Klaviyo profile lookup, listing, and deduplicated event submission for Dex. The connector uses the public REST/JSON API at revision `2026-10-15` with a private API key.

| Operation | Endpoint | Happy branch |
| --- | --- | --- |
| `getProfile` | `GET /api/profiles/{id}` | `found` with profile ID and email |
| `createEvent` | `POST /api/events` | `accepted` after HTTP 202 |
| `listProfiles` | `GET /api/profiles` | `listed` with profile IDs, email addresses, and next cursor |

`listProfiles` uses the existing `profiles:read` scope. `pageSize` accepts 1–100, with zero using 20; blank `cursor` starts the first page. Optional `email` selects an exact match. The response retains only profile IDs and email addresses, and extracts `page[cursor]` from Klaviyo's next link. Pass `nextCursor` into the next request. See [Get Profiles](https://developers.klaviyo.com/en/reference/get_profiles).

`createEvent` derives `unique_id` as the SHA-256 hex digest of Dex's stable connector call ID and sends it in `data.attributes.unique_id`. Retries reuse the same value. Klaviyo deduplicates on `(profile, metric, unique_id)`, so a retry cannot produce a second event for the same logical call. The 202 response means the event was validated and queued, not that asynchronous processing completed. Klaviyo may silently drop events for test email domains such as `example.com` and `test.com`.

The Python package is [`dex-connector-klaviyo`](python/README.md), imported as
`dex_connectors.klaviyo`.

The TypeScript package is [`@superdurable/connector-klaviyo`](typescript/README.md). Its [profile event example](typescript/examples/profile-event/README.md) looks up one profile and submits an event through a real Dex Worker and Client.

The [Python directory Flow](python/examples/profile_directory/flow.py) and [TypeScript directory Flow](typescript/examples/profile-directory/flow.ts) expose `listProfiles` on the static `klaviyo` connection. Their integration tests fetch a second page with the cursor returned by the first.

## Authorization

Sign in at [Klaviyo API keys](https://www.klaviyo.com/settings/account/api-keys), open **Settings > API keys**, and select **Create Private API Key**. Name the key, grant `profiles:read` and `events:write`, create it, and copy the `pk_`-prefixed secret once. Paste it into Dex Web Connections' secret `private_api_key` field. Blank prevents requests. The secret travels only in `Authorization: Klaviyo-API-Key`. Leave `baseUrl`, `timeout`, and `maxResponseBytes` blank for their displayed defaults. Override for a compatible gateway, a slower network, or larger profile responses.

## Failure behavior

| Condition | Route |
| --- | --- |
| Profile found or event accepted | `found` or `accepted` |
| Profile missing | `notFound` |
| Definite provider rejection; for `createEvent` only HTTP 400, 401, 403, 404, 411, 413, 414, 415, or 422 | `providerRejected` |
| Malformed or oversized profile response | `invalidResponse` |
| Invalid input or credentials, malformed stored credential material, or a connection that needs reauthorization, is missing or no longer selected, or that the credential broker refused | `defect` |
| Transport failure, 408, 409, 429, 5xx, any other `createEvent` status (the manifest declares it `repeatOnUnknown: safe`), or any other credential lookup failure, such as an unavailable broker | Retry with Dex's default one-hour budget |

Only happy branches are wired in the [profile event example](go/examples/profile-event). Other branches fail their Flow. There is no `uncertain` branch because the unique ID makes event submission repeat-safe.

## Mocks

The generated `klaviyomock` defaults include a Meridian profile, a profile page, and an accepted signup event. The example's mock-backed real-Dex test checks event submission and one profile-list page.

## Sources and verification

- [Get Profile](https://developers.klaviyo.com/en/reference/get_profile) documents the endpoint, `profiles:read`, revision header, and HTTP 200.
- [Create Event](https://developers.klaviyo.com/en/reference/create_event) documents the endpoint, `events:write`, revision header, and HTTP 202.
- [Events API overview](https://developers.klaviyo.com/en/reference/events_api_overview) documents `unique_id` deduplication, event JSON, asynchronous processing, and test-domain behavior.
- [Authenticate API requests](https://developers.klaviyo.com/en/docs/authenticate_) documents private key creation, scopes, and the authorization header.

Live Klaviyo authorization, event delivery, and profile responses remain unverified. CI runs the mock-backed real-Dex test.
