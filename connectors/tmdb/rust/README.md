# TMDB Rust connector

Search TMDB movies, TV series and people, or retrieve a record by its signed 64-bit ID.
Every query resolves the current API Read Access Token from the named `tmdb` connection.
Configure that connection in Dex Web before starting the Worker. [Connection setup](../README.md#authorization)

| Operation | Step factory | Runnable Flow |
| --- | --- | --- |
| `searchMovies` | `new_search_movies_step` | [SearchMovies](examples/search_movies.rs) |
| `getMovie` | `new_get_movie_step` | [GetMovie](examples/get_movie.rs) |
| `searchTV` | `new_search_tv_step` | [SearchTV](examples/search_tv.rs) |
| `getTV` | `new_get_tv_step` | [GetTV](examples/get_tv.rs) |
| `searchPeople` | `new_search_people_step` | [SearchPeople](examples/search_people.rs) |
| `getPerson` | `new_get_person_step` | [GetPerson](examples/get_person.rs) |

A search accepts nonblank `query` text and an optional page from 1 through 500. Zero omits
the page parameter. An empty results array is a successful search. Lookups require a positive
ID and check the response ID. HTTP 404 selects `notFound` for lookups and `providerRejected`
for searches. All six operations retry HTTP 408, 429, 5xx and transport interruptions.

## Run the examples

Start Dex with `dexcli dev -open=false` and load the Worker's project environment.
From this checkout, run
`cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_movie`.
Start `RustTMDBGetMovie` with `{"id":343611}`. Each example in the table runs its own Worker.
Search Flows accept `query` and `page`, for example `{"query":"Jack Reacher","page":1}`.

Set `DEX_FLOW_SERVICE_ADDRESS` to the local Dex address. Run
`cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked`
to replay the Go scenarios and exercise every example across a 503 retry.

Generate a strict FDG 2.0 graph for any example using its source path, for example
`dexcli visualize examples/get_movie.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/tmdb-rust-get-movie`.

The source analyzer warns about the SDK Query Step and its completion edge. The real Worker integration tests exercise that transition in all six Flows.
