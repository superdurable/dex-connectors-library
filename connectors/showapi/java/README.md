# ShowAPI weather area lookup for Java

The [example Worker](examples/io/superdurable/dexconnectors/showapi/WeatherAreaLookupWorker.java) resolves a place name to forecast region codes.
Follow the [connector guide](../README.md) to configure the `showapi` connection
in Dex Web with your Weather Forecast subscription and AppKey.

Pass a city or district name in `area`. After trimming whitespace, it must
contain 1 to 100 Unicode characters and no line breaks. The `found` branch
returns up to 100 matches in provider order. An empty list is a successful
lookup. Each match contains a province, place name and forecast region code.
Temporary failures retry up to three attempts within a minute. Each request
may consume paid quota.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its
server address. From this directory, run the tests. To serve the example,
configure the Worker environment for your Dex project and run the second command.

```sh
./gradlew --include-build ../../../sdkjava test dexDevTest
./gradlew --include-build ../../../sdkjava weatherAreaLookupWorker
```

Generate the Flow Definition Graph and run its application lint checks.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/showapi/WeatherAreaLookupWorker.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/showapi-java-weather-regions
```
