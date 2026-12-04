# TMDB connector for Python

Install with `pip install dex-connector-tmdb==0.3.0`. The package requires
`dex-connectors-sdk==0.1.0` and `dex-python-sdk>=1.28.0`, and implements the
six movie, TV series and person Queries with the same branches,
defaults, and failure classification as the Go module.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `searchMovies` | `new_search_movies_step` | `searched` | `providerRejected`, `invalidResponse`, `defect` |
| `getMovie` | `new_get_movie_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `searchTV` | `new_search_tv_step` | `searched` | `providerRejected`, `invalidResponse`, `defect` |
| `getTV` | `new_get_tv_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `searchPeople` | `new_search_people_step` | `searched` | `providerRejected`, `invalidResponse`, `defect` |
| `getPerson` | `new_get_person_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |

`searchMovies` requires non-blank `query` text; `page` zero means TMDB's first
page and may be at most 500. `getMovie` requires a positive movie ID, rejects a
response for another ID as `invalidResponse`, and selects `notFound` for HTTP
404. 408, 429, 5xx, and transport failures retry; other non-200 responses
select `providerRejected`.

## Authorization

Create a Dex Web connection named `tmdb` as described in the
[connector README](../README.md#authorization). The API Read Access Token
travels only in the `Authorization: Bearer` header and is resolved for every
attempt.

## Example

[`examples/movie_search`](examples/movie_search/flow.py) checks the search
text, searches with `new_search_movies_step`, and records the page. Run the
Worker with `uv run python -m examples.movie_search.worker` after `dexcli dev`
has loaded a project containing the `tmdb` connection.

The same Worker registers [FindSeriesFlow](examples/movie_search/series.py) and
[FindPersonFlow](examples/movie_search/person.py). Each returns details for the first match.
An empty page completes the Flow without a result.

Generate a strict FDG for either Flow from the package directory with
`uv run dexcli visualize examples/movie_search/series.py --language python --schema-version 2.0 --lint app --open=false --json --out /tmp/tmdb-series`.
Use `person.py` for the person lookup.

## Tests

`tmdbmock.Mock` scripts all six Queries and defaults to the manifest mock answers.
Run `uv run pytest tests` for provider parity and manifest contract checks.

With a local Dex server running, set `DEX_FLOW_SERVICE_ADDRESS` and run
`uv run pytest examples/movie_search/integration_test.py` to exercise the search and lookup Steps.
