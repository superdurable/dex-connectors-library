# OpenWeatherMap Rust connector

Read current conditions and three-hour forecast entries by latitude and longitude. Both
queries accept `standard`, `metric` or `imperial` units. Blank uses `standard`.
Configure the `openweathermap` connection in Dex Web and supply its project environment
to the Worker. Each attempt resolves the API key from that connection. [Authorization guide](../README.md#authorization-and-configuration)

| Operation | Step factory | Runnable example |
| --- | --- | --- |
| `getCurrentWeather` | `new_get_current_weather_step` | [GetCurrentWeather](examples/get_current_weather.rs) |
| `getForecast` | `new_get_forecast_step` | [GetForecast](examples/get_forecast.rs) |

HTTP 404 selects `notFound`. Both queries retry after HTTP 408, 429, 5xx or a transport
interruption. Malformed or oversized successful responses select `invalidResponse`.
Forecasts retain the provider's signed 64-bit UTC timestamps in seconds.

## Run the examples

Start Dex with `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its gRPC address.
From this checkout, run
`cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_forecast`
and start `RustOpenWeatherMapGetForecast` with `{"latitude":37.7,"longitude":-122.4,"units":"metric"}`.
Use `get_current_weather` for the `RustOpenWeatherMapGetCurrentWeather` Worker.

Run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked`
to replay the Go recordings and run both examples across a provider retry. Generate a strict
FDG 2.0 graph with
`dexcli visualize examples/get_forecast.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/openweathermap-rust-forecast`.

The source analyzer warns about the SDK Query Step and its completion edge. The Worker integration tests exercise that transition for both operations.
