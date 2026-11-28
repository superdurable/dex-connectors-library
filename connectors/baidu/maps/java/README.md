# Baidu Maps Java connector

The [geocoding Flow](examples/io/superdurable/dexconnectors/maps/GeocodeAddressFlow.java) accepts a Chinese street address and an optional city.
The address limit is 128 UTF-8 bytes, and the city limit is 128 bytes. Leave the city blank for an unrestricted search.
The Flow returns the BD-09 longitude and latitude, the exact-match flag, the confidence and comprehension scores, and the match level.

## Run the example

The standalone Worker reads `BAIDU_MAPS_API_KEY` from its environment. Set `BAIDU_MAPS_BASE_URL` only for an approved proxy or local provider fixture. Applications using a loaded Dex project can bind `BaiduMapsClient.fromProject(project, "baidu-maps")` to pick up rotated connection credentials on subsequent requests. Follow the [connection guide](../README.md) to create the provider key.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service. From this directory run
`./gradlew baiduMapsWorker` to start the [Worker](examples/io/superdurable/dexconnectors/maps/BaiduMapsWorker.java).
Start `JavaBaiduMapsGeocodeAddress` with the input `{"address":"北京市海淀区上地十街10号","city":"北京市"}`.

Generate its strict Flow Definition Graph with
`dexcli visualize examples/io/superdurable/dexconnectors/maps/GeocodeAddressFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/baidu-maps-java`.

Dex CLI currently reports the SDK Query Step as external and its return Step as unreachable in the static graph.
The Worker integration test checks that actual branch transition.

## Verification

Run `./gradlew test dexDevTest` with Dex available at the configured address. The tests replay
Go-recorded provider requests and run the example through a 503 retry using a local HTTP fixture.
