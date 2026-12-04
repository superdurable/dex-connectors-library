# OpenWeatherMap TypeScript connector

The `@superdurable/connector-openweathermap` package provides `getCurrentWeather` and `getForecast` Dex Queries. Both accept decimal latitude and longitude. `units` is `standard`, `metric`, or `imperial`; blank uses `standard`. The connector reads the API key from a named Dex connection and sends it as OpenWeatherMap's `appid` query parameter.

## Runnable weather Flow

[The weather example](examples/weather/flow/workflow.ts) calls `getCurrentWeather` from a Dex Worker using the static connection name `openweathermap`. Only `found` is wired. The `notFound`, `providerRejected`, `invalidResponse`, and `defect` outcomes fail the Flow. The input contains coordinates and units, never an API key.

The project connection accepts the manifest `timeout` setting as a Go duration such as `1m` or an integer nanosecond value; it applies that limit to each provider request. Leave it blank to use the manifest default.

Start `dexcli dev` and set `DEX_FLOW_SERVICE_ADDRESS` to its gRPC address. In Dex Web Connections, create the `openweathermap` connection and follow the API-key guide at <https://home.openweathermap.org/api_keys>. Keep the secret in the connection. Set `DEX_CONNECTOR_CONFIG_FILE` to the private Dex Web `connections.json` file, then run these commands from this package directory:

```sh
npm run example:weather
npm run example:weather:start -- examples/weather/input.example.json
```

The first command runs the Worker; run the second in another terminal. The starter prints the current-weather result. The package's [example README](examples/weather/README.md) has the strict Flow Definition Graph and integration-test commands.

Live OpenWeatherMap authorization and API responses have not been verified. The local integration test uses a fixture provider and real Dex Worker/Client.

## Forecast timestamps in v0.2.0

`ForecastEntry.timestamp` now has type `SignedInteger`. Ordinary Unix timestamps are still
numbers. A timestamp beyond the safe JavaScript integer range carries its exact decimal token
in `rawJSON`. Before arithmetic, narrow with `typeof timestamp === 'number'` or convert the
decimal token to `BigInt`. The forecast Worker uses `forecastJSONCodec` on the Step receiving
the result. The same codec reads the final Flow output while keeping temperatures as numbers.
[Runnable forecast Flow](examples/weather/flow/forecast.ts)
