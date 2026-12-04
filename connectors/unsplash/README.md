# Unsplash connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/unsplash/go@v0.3.0`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/unsplash`.

Go, Python, and TypeScript all support the 15 operations below, including public photo, collection, user, and topic reads and download tracking. The connector uses the public JSON API with an application Access Key in `Authorization: Client-ID`.

| Operation | Endpoint | Happy branch |
| --- | --- | --- |
| `searchPhotos` | `GET /search/photos` | `searched` with a possibly empty page |
| `getPhoto` | `GET /photos/{id}` | `found` with one photo |
| `listPhotos` | `GET /photos` | `listed` with an editorial page |
| `getRandomPhoto` | `GET /photos/random` | `found` with one random photo |
| `searchCollections` | `GET /search/collections` | `searched` with a collection page |
| `listCollections` | `GET /collections` | `listed` with a collection page |
| `getCollection` | `GET /collections/{id}` | `found` with one collection |
| `listCollectionPhotos` | `GET /collections/{id}/photos` | `listed` with a photo page |
| `getUser` | `GET /users/{username}` | `found` with one public profile |
| `listUserPhotos` | `GET /users/{username}/photos` | `listed` with a photo page |
| `searchUsers` | `GET /search/users` | `searched` with a profile page |
| `listTopics` | `GET /topics` | `listed` with a topic page |
| `getTopic` | `GET /topics/{id}` | `found` with one topic |
| `listTopicPhotos` | `GET /topics/{id}/photos` | `listed` with a photo page |
| `trackPhotoDownload` | `GET /photos/{id}/download` | `tracked` with the provider image URL |

Each photo result includes Unsplash-hosted image URLs and attribution URLs. Applications must hotlink `regularUrl` and attribute the photographer and Unsplash; do not download and serve the image from your own host. For a download-like action, call `trackPhotoDownload` once for the selected photo. It is a limited Mutation because Unsplash counts each successful call and offers no call-level deduplication; an uncertain outcome can cause up to three possible events.

The Python package is [`dex-connector-unsplash`](python/README.md), imported as
`dex_connectors.unsplash`. The TypeScript package is
[`@superdurable/connector-unsplash`](typescript/README.md), with a runnable
[photo search Flow](typescript/examples/photo-search).

## Authorization

Sign in at [Unsplash Your apps](https://unsplash.com/oauth/applications), choose **New Application**, accept the API guidelines, enter an application name and description, and copy the displayed **Access Key** string. Paste it into Dex Web Connections' secret `access_key` field. Blank prevents requests. Leave `baseUrl`, `timeout`, and `maxResponseBytes` blank for their displayed defaults. Override them only for a compatible gateway, a slower network, or larger photo pages. The key is never placed in a URL.

The application key cannot create or modify collections, photos, or profiles,
or access private resources. Unsplash requires a user's OAuth bearer token and
write scopes for those actions; adding them requires a separate authorization
method and connection migration.

## Failure behavior

| Condition | Route |
| --- | --- |
| Valid read or download tracking | Its operation's happy branch |
| Missing photo | `notFound` |
| Definite provider rejection | `providerRejected` |
| Malformed or oversized response | `invalidResponse` |
| Invalid input or missing credentials | `defect` |
| Transport failure, 408, 429, or 5xx | Retry with Dex's default one-hour budget |

`trackPhotoDownload` selects `uncertain` if its event may have succeeded but
cannot be confirmed after the send cap; it never exposes the application key.

Only the happy branch is wired in the [Go photo search example](go/examples/photo-search) and [TypeScript photo search example](typescript/examples/photo-search); optional branches fail each Flow.

## Mocks

The generated `unsplashmock` defaults return representative public resources.
The example's mock-backed real-Dex test checks photo search and collection
browsing through a Worker and Client.

## Sources and verification

- [Unsplash API documentation](https://unsplash.com/documentation) documents application registration, `Client-ID` authentication, public endpoints, inputs, response fields, and HTTP statuses.
- [Unsplash API guidelines](https://help.unsplash.com/en/articles/2511245-unsplash-api-guidelines) document image hotlinking, attribution, and download tracking.

Live Unsplash authorization and provider responses remain unverified. The Go mock-backed Flow test and both language integrations exercise public application paths on a local Dex server. Python and TypeScript replay the Go-recorded scenarios and also run each new Flow with a stand-in provider, including a retry after a tracking request receives 503.
