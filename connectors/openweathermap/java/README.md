# OpenWeatherMap Java connector

Read current conditions and three-hour forecast entries by latitude and longitude. Both
queries accept `standard`, `metric` or `imperial` units. Blank uses `standard`.
Configure the `openweathermap` connection in Dex Web and supply its project environment
to the Worker. Each attempt resolves the API key from that connection. [Authorization guide](../README.md#authorization-and-configuration)

| Operation | Step factory | Runnable example |
| --- | --- | --- |
| `getCurrentWeather` | `OpenWeatherMapSteps.newGetCurrentWeatherStep` | [GetCurrentWeather](examples/io/superdurable/dexconnectors/openweathermap/GetCurrentWeatherFlow.java) |
| `getForecast` | `OpenWeatherMapSteps.newGetForecastStep` | [GetForecast](examples/io/superdurable/dexconnectors/openweathermap/GetForecastFlow.java) |

HTTP 404 selects `notFound`. Both queries retry after HTTP 408, 429, 5xx or a transport
interruption. Malformed or oversized successful responses select `invalidResponse`.
Forecasts retain the provider's signed 64-bit UTC timestamps in seconds.

## Run the examples

Start Dex with `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its gRPC address.
Run `./gradlew openWeatherMapWorker` from this directory. The Worker serves
`JavaOpenWeatherMapGetCurrentWeather` and `JavaOpenWeatherMapGetForecast`.
Use `{"latitude":37.7,"longitude":-122.4,"units":"metric"}` to start either Flow in Dex Web.

Run `./gradlew test dexDevTest assemble` to replay the Go recordings, run both examples
across a provider retry, and build the JAR. Generate a strict FDG 2.0 graph with
`dexcli visualize examples/io/superdurable/dexconnectors/openweathermap/GetForecastFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/openweathermap-java-forecast`.

The source analyzer warns about the SDK Query Step and its completion edge. The Worker integration tests exercise that transition for both operations.
