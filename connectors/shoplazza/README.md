# Shoplazza connector

This Go connector exposes the read-only `GetShop` Query and a runnable [shop inspection Flow](go/examples/shop-inspection/README.md). It calls Shoplazza's [current v202701 Get shop API](https://www.shoplazza.dev/api/202701/shop-detail) with the `read_shop` permission. The request selects only `id`, `name`, `domain`, and `currency`; contact and address fields are not retained.

After release, install `github.com/superdurable/dex-connectors-library/connectors/shoplazza/go@v0.1.1`. Configure the store's `*.myshoplaza.com` system domain and a protected private-app Access Token in Dex Web Connections. Shoplazza's [private-app guide](https://www.shoplazza.dev/docs/app/getting-started/create-private-app) explains Apps > Manage Private Apps > Create App, granting `read_shop`, and viewing the generated token. The [API usage guide](https://www.shoplazza.dev/docs/app/building-blocks/rest-api/api-usage) defines the HTTPS host and `Access-Token` header. The [changelog](https://www.shoplazza.dev/changelog) marks v202701 current, released 2026-10-10.

The Query retries transport errors, HTTP 408, 429 (respecting `Retry-After`), and 5xx responses under Dex's default one-hour budget. A definitive provider rejection selects `providerRejected`; invalid credentials select `defect`; malformed or oversized responses select `invalidResponse`. Provider response bodies and credentials are not copied into failures, receipts, or Flow results.

## Verification

```bash
cd connectors/shoplazza/go
GOWORK=off go test ./...
GOWORK=off go vet ./...
```

Provider tests use a local HTTP server. The example integration suite runs on a real Dex dev server with both the generated mock and a local HTTP provider. Live Shoplazza authorization, `read_shop` grant, token rotation, and API behavior need verification with a user-controlled store connection.

## Python

The `python/` package provides the `getShop` Query. Run its checked-in example from `python/examples/`.
## TypeScript

`@superdurable/connector-shoplazza` provides the `getShop` Query and a [runnable TypeScript Dex example](typescript/examples/basic/README.md). The package replays Go-recorded provider scenarios with `npm run check`, and `npm run test:integration` verifies retry and persistence against `dexcli dev -open=false`. Real provider credentials and live API behavior have not been verified.

The [Java](java/README.md) and [Rust](rust/README.md) packages implement the same query and provide project-bound Workers. All five languages keep the store ID exact through signed 64-bit JSON. If a selected store field repeats the access token, the query returns an empty `defect` result.
