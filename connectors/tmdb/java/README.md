# TMDB Java connector

Search TMDB movies, TV series and people, or retrieve a record by its signed 64-bit ID.
Every query resolves the current API Read Access Token from the named `tmdb` connection.
Configure that connection in Dex Web before starting the Worker. [Connection setup](../README.md#authorization)

| Operation | Step factory | Runnable Flow |
| --- | --- | --- |
| `searchMovies` | `TMDBSteps.newSearchMoviesStep` | [SearchMovies](examples/io/superdurable/dexconnectors/tmdb/SearchMoviesFlow.java) |
| `getMovie` | `TMDBSteps.newGetMovieStep` | [GetMovie](examples/io/superdurable/dexconnectors/tmdb/GetMovieFlow.java) |
| `searchTV` | `TMDBSteps.newSearchTVStep` | [SearchTV](examples/io/superdurable/dexconnectors/tmdb/SearchTVFlow.java) |
| `getTV` | `TMDBSteps.newGetTVStep` | [GetTV](examples/io/superdurable/dexconnectors/tmdb/GetTVFlow.java) |
| `searchPeople` | `TMDBSteps.newSearchPeopleStep` | [SearchPeople](examples/io/superdurable/dexconnectors/tmdb/SearchPeopleFlow.java) |
| `getPerson` | `TMDBSteps.newGetPersonStep` | [GetPerson](examples/io/superdurable/dexconnectors/tmdb/GetPersonFlow.java) |

A search accepts nonblank `query` text and an optional page from 1 through 500. Zero omits
the page parameter. An empty results array is a successful search. Lookups require a positive
ID and check the response ID. HTTP 404 selects `notFound` for lookups and `providerRejected`
for searches. All six operations retry HTTP 408, 429, 5xx and transport interruptions.

## Run the examples

Start Dex with `dexcli dev -open=false` and load the Worker's project environment.
Run `./gradlew tMDBWorker` from this directory. The Worker registers all six Flows.
Start `JavaTMDBGetMovie` with a movie ID, for example `{"id":343611}`.
Each search Flow accepts `query` and `page`, for example `{"query":"Jack Reacher","page":1}`.

Set `DEX_FLOW_SERVICE_ADDRESS` to the local Dex address and run `./gradlew test dexDevTest assemble`.
This builds the JAR, replays the Go scenarios, and runs each example across a 503 retry.

Generate a strict FDG 2.0 graph for any Flow using its source path, for example
`dexcli visualize examples/io/superdurable/dexconnectors/tmdb/GetMovieFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/tmdb-java-get-movie`.

The source analyzer warns about the SDK Query Step and its completion edge. The real Worker integration tests exercise that transition in all six Flows.
