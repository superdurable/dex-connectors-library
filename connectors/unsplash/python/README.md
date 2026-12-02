# Unsplash connector for Python

Install with `pip install dex-connector-unsplash==0.2.0`. The package requires
`dex-connectors-sdk==0.12.0` and `dex-python-sdk>=1.28.0`. It supports all 15 operations, including photo, collection, photographer, and topic reads and download tracking. [Operations and branches](../README.md)

Custom connections using `new_connection_with_operations` must supply handlers for the 13 added operations. `trackPhotoDownload` is a Mutation with a default cap of three possible sends. An unconfirmed event at the cap takes the `uncertain` branch.

`searchPhotos` requires a phrase and accepts `per_page` up to 30. Every photo
must carry an ID, a photographer name, and HTTPS page, image, and photographer
links, or the response is `invalidResponse`. `getPhoto` maps 404 to `notFound`.
408, 429, 5xx, and transport failures retry; 401 and 403 select
`providerRejected` with authentication and authorization kinds.

## Authorization

Create a Dex Web connection named `unsplash` as described in the
[connector README](../README.md#authorization). The access key travels only in
the `Authorization: Client-ID` header and is resolved for every attempt.

## Example

[`examples/photo_search`](examples/photo_search/flow.py) searches photos by
phrase and records the page. Run the Worker with
`uv run python -m examples.photo_search.worker` after `dexcli dev` has loaded a
project containing the `unsplash` connection.

## Tests

`unsplashmock.Mock` scripts the Queries and tracking Mutation and defaults to the manifest answers.
Run `uv run pytest tests` for provider parity and manifest contract checks. The resource Flows also run against a local Dex server and Go-recorded provider responses. Live Unsplash authorization and provider behavior remain unverified. [Resource Flow examples](examples/photo_search/README.md)
