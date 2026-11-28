# NewsAPI Connector

Moved from `github.com/superdurable/dex-connectors-library/connectors/newsapi`.

Search recent news articles through NewsAPI's
[everything endpoint](https://newsapi.org/docs/endpoints/everything) with a
typed Dex Query Step. Use the [company news example](go/examples/company-news/README.md)
to collect the newest headlines that name one company.

Its Go module is `github.com/superdurable/dex-connectors-library/connectors/newsapi/go`.
The connector ID is `newsapi`.
Go, Python, TypeScript, Java, and Rust implement all three read-only Queries. The publisher headlines
examples list matching sources, then request a page of headlines using their IDs.
See the [Python Flow](python/examples/publisher_headlines/flow.py) and the
[TypeScript Flow](typescript/examples/publisher-headlines/flow.ts).

The Python package is [`dex-connector-newsapi`](python/README.md), imported as
`dex_connectors.newsapi`.

## TypeScript

Install `@superdurable/connector-newsapi@0.2.0` for the typed
article, headline, and publisher Query factories, provider client, and scripted mock.
The runnable [TypeScript company-news Flow](typescript/examples/company-news/README.md)
uses the static `newsapi` connection and tests the Step through a real Dex
Worker and Client. See the [TypeScript package README](typescript/README.md)
for setup, provider behavior, and the Worker snippet.

## Java and Rust

Java applications use `io.superdurable:dex-connector-newsapi:0.1.0`. Bind a
loaded Dex project with `NewsAPIClient.fromProject(project, "newsapi")`. The
`NewsSteps` factories accept typed queries for historical article search,
current headlines, and the publisher directory. The [example Worker](java/examples/io/superdurable/dexconnectors/newsapi/NewsAPIWorker.java)
registers all three Flows. From `java/`, run `./gradlew newsAPIWorker` with
`NEWSAPI_API_KEY` supplied in the Worker's environment and
`DEX_FLOW_SERVICE_ADDRESS` pointing to Dex.

Rust applications use `dex-connector-newsapi` version `0.1.0`. The
[article search example](rust/examples/search_articles.rs) opens the named
`newsapi` connection from the Dex project. From `rust/`, run
`cargo run --example search_articles`, `cargo run --example get_top_headlines`,
or `cargo run --example list_sources` to serve the corresponding Flow.

| Query | Input for either example | Successful output |
| --- | --- | --- |
| `searchArticles` | `{"query":"space"}` | Article page on `searched` |
| `getTopHeadlines` | `{"country":"us"}` | Article page on `found` |
| `listSources` | `{"language":"en"}` | Publisher directory on `listed` |

The public factories accept the complete operation input. Article search defaults to 100 articles per page and current headlines
default to 20. Both return one-based page numbers and UTC publication times. All
three queries resolve the API key for each HTTP attempt.

With a local `dexcli dev -open=false` running, set `DEX_FLOW_SERVICE_ADDRESS`
and run `./gradlew test dexDevTest` in `java/` and `cargo test --all-targets --locked`
in `rust/`. The tests replay the Go recordings and run each Flow through a
temporary provider outage. To inspect the Flow Definition Graphs, run these
commands from this connector's directory.

```sh
for flow in SearchArticles GetTopHeadlines ListSources; do
  dexcli visualize "java/examples/io/superdurable/dexconnectors/newsapi/${flow}Flow.java" --language java --schema-version 2.0 --lint app --open=false --json --out "/tmp/newsapi-java-$flow"
done
for flow in search_articles get_top_headlines list_sources; do
  dexcli visualize "rust/examples/$flow.rs" --language rust --schema-version 2.0 --lint app --open=false --json --out "/tmp/newsapi-rust-$flow"
done
```

The visualizer displays the SDK Query Step as external. The graphs also report the
completion Step as unreachable. The real Worker tests exercise
the selected branch and check the result of that completion Step.

## Operation

| Factory | Input | Required branch | Optional branches |
| --- | --- | --- | --- |
| `NewSearchArticlesStep` | `SearchArticlesInput` | `searched` | `providerRejected`, `invalidResponse`, `defect` |
| `NewGetTopHeadlinesStep` | `GetTopHeadlinesInput` | `found` | `providerRejected`, `invalidResponse`, `defect` |
| `NewListSourcesStep` | `ListSourcesInput` | `listed` | `providerRejected`, `invalidResponse`, `defect` |

`GetTopHeadlinesInput` accepts a lowercase two-letter `Country`, one of NewsAPI's seven headline `Category` values, source IDs, or a `Query`. `Sources` cannot accompany `Country` or `Category`. `PageSize` is 1–100 and defaults to 20; `Page` starts at 1. `ListSourcesInput` filters publishers by `Category`, two-letter `Language`, and two-letter `Country`; blank fields include all values. Both queries use `X-Api-Key` and retry rate limits, temporary provider errors, and transport failures.

`SearchArticlesInput` sends only the fields an application sets, so NewsAPI
applies its own defaults to the rest:

| Field | NewsAPI parameter | Accepted values |
| --- | --- | --- |
| `Query` | `q` | up to 500 characters; quoted phrases, `+`, `-`, `AND`, `OR`, `NOT`, and parentheses |
| `SearchIn` | `searchIn` | `title`, `description`, `content`; empty searches all three |
| `Sources` | `sources` | up to 20 lowercase NewsAPI source IDs, such as `bbc-news` |
| `Domains`, `ExcludeDomains` | `domains`, `excludeDomains` | domain names such as `techcrunch.com` |
| `From`, `To` | `from`, `to` | a date such as `2026-01-05`, a UTC time such as `2026-01-05T07:00:00`, or an RFC 3339 time |
| `Language` | `language` | `ar de en es fr he it nl no pt ru sv ud zh`; empty returns every language |
| `SortBy` | `sortBy` | `publishedAt` (NewsAPI's default), `relevancy`, `popularity` |
| `PageSize`, `Page` | `pageSize`, `page` | 1 through 100 (zero uses NewsAPI's 100), and a 1-based page (zero is page 1) |

`Query`, `Sources`, or `Domains` must be set. The connector form-encodes every
value, so a company name such as `AT&T` or `#1 + Co` reaches NewsAPI intact.

The result is an `ArticlePage` with `TotalResults`, `Articles`, `Page`, and
`HasMore`. Each `Article` keeps NewsAPI's fields. `Author`, `Description`,
`URLToImage`, `Content`, and `Source.ID` are pointers that stay nil when NewsAPI
sends null, so an application can tell a missing value from an empty one.
`PublishedAt` is UTC. NewsAPI keeps removed articles in results with the title
`[Removed]`; the connector returns them unchanged. `Title`, `Description`, and
`Content` are untrusted provider text: escape them before rendering HTML.
`Articles` marshals as an empty JSON array on every terminal branch when no
articles are returned, including provider rejection and invalid input.

Use the generated factory in [the runnable Flow](go/examples/company-news/flow/workflow.go).
`NewProjectConnection` opens the connection from the project configuration that
`projectconfig.LoadFromEnvironment` loads. `New` and `NewConnection` build a
connection for tests, and `WithHTTPClient` supplies a transport.

## Execution contract

`searchArticles` is a read-only Query with async durability, a 30-second Execute
timeout, and unlimited attempts within one hour, with exponential backoff from 1 second to five minutes. Each attempt makes one HTTP request. Redirects are not
followed.

| NewsAPI response | Outcome | Failure kind |
| --- | --- | --- |
| 200 with `status: ok` | `searched` | none |
| 401, or `apiKeyInvalid`, `apiKeyDisabled`, `apiKeyMissing` | `providerRejected` | `AUTHENTICATION` |
| `apiKeyExhausted` | `providerRejected` | `QUOTA_EXHAUSTED` |
| `parameterInvalid`, `parametersMissing`, `sourcesTooMany`, `sourceDoesNotExist` | `providerRejected` | `VALIDATION` |
| 426, such as `maximumResultsReached` or a date older than the plan allows | `providerRejected` | `AUTHORIZATION` |
| 429 `rateLimited` | Retry, honoring `Retry-After` | `RATE_LIMIT` |
| 408, 5xx, transport failure, interrupted body | Retry | `AVAILABILITY` |
| any other status | `providerRejected` | `PROVIDER_REJECTION` |
| malformed JSON, a non-`ok` status, missing fields, more articles than the page size, an oversized body | `invalidResponse` | `PROTOCOL` or `RESPONSE_TOO_LARGE` |

Invalid input, a missing key, or a key that cannot travel in one HTTP header
selects `defect` before a request is sent. A Failure names only NewsAPI's
documented error code, never NewsAPI's message text. An unwired optional branch
fails the Flow. The connector has no Mutation, idempotency key, or Trigger.

The free Developer plan allows 100 requests a day for development only, delays
articles by 24 hours, and searches about one month back. A daily-quota
`rateLimited` response retries within the one-hour window and then fails the
Step, so route Execute failure when a Flow must record that outcome.

| Configuration | Default | Meaning |
| --- | --- | --- |
| `baseUrl` | `https://newsapi.org/v2` | API base URL; HTTPS, or HTTP for a loopback test server |
| `timeout` | `15s` | HTTP request timeout |
| `maxResponseBytes` | `2097152` | Maximum response body size in bytes |

## Security

The API key is a `secretString` credential resolved for every call, so a
replaced key applies without restarting the Worker. It travels only in the
`X-Api-Key` header and never in a URL, Result, Failure, receipt, or log. Create
the key at [newsapi.org/account](https://newsapi.org/account) and store it only
in Dex Web **Connections**.

## Verification

From `connectors/newsapi`:

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 GOWORK=off go test -tags=integration ./examples/company-news/... -count=1
```

The provider tests cover the header-only key, query encoding, null-preserving
article fields, removed articles, every documented error code, input
validation, malformed and oversized responses, transport failure, and credential
replacement. The example's real Dex suite covers the found route, an unwired
`providerRejected` outcome, a retried outage, an unwired `invalidResponse`, and
invalid start input.

An opt-in live test makes two NewsAPI requests, which count against the key's
daily allowance: one with a wrong key, which must select `providerRejected`
with `AUTHENTICATION`, and one three-article title search:

```bash
NEWSAPI_CONNECTOR_TEST_API_KEY=... GOWORK=off go test -tags=live -run TestLive ./...
```

## Mocks

`newsapimock` answers an unscripted `searchArticles` call with two Meridian articles dated October 25 and 26, 2026; `invalidKey` selects the provider rejection for an invalid API key. The [company news example](go/examples/company-news/flow/workflow_mock_integration_test.go) runs the default through a real Dex Worker and checks the mapped search input.

```go
mock := newsapimock.New(t, ConnectionName)
flow, harness := newCompanyNewsIntegrationHarnessWithConnection(t, mock.Connection())
```

Install this release with `go get github.com/superdurable/dex-connectors-library/connectors/newsapi/go@v0.24.0`.
