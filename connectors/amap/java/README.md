# Amap Java connector

The [geocoding Flow](examples/io/superdurable/dexconnectors/amap/GeocodeAddressFlow.java) accepts a Chinese street address and an optional city.
The address limit is 512 UTF-8 bytes, and the city limit is 128 bytes. Leave the city blank for an unrestricted search.
Amap returns candidates in provider order. The longitude is the first coordinate in each location pair. An empty list is a successful lookup.

## Run the example

The standalone Worker reads `AMAP_API_KEY` from its environment. Set `AMAP_BASE_URL` only for an approved proxy or local provider fixture. Applications using a loaded Dex project can bind `AmapClient.fromProject(project, "amap")` to pick up rotated connection credentials on subsequent requests. Follow the [connection guide](../README.md) to create the provider key.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service. From this directory run
`./gradlew amapWorker` to start the [Worker](examples/io/superdurable/dexconnectors/amap/AmapWorker.java).
Start `JavaAmapGeocodeAddress` with the input `{"address":"北京市朝阳区阜通东大街6号","city":"北京"}`.

Generate its strict Flow Definition Graph with
`dexcli visualize examples/io/superdurable/dexconnectors/amap/GeocodeAddressFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/amap-java`.

Dex CLI currently reports the SDK Query Step as external and its return Step as unreachable in the static graph.
The Worker integration test checks that actual branch transition.

## Verification

Run `./gradlew test dexDevTest` with Dex available at the configured address. The tests replay
Go-recorded provider requests and run the example through a 503 retry using a local HTTP fixture.
