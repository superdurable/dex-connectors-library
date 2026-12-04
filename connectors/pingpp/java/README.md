# Ping++ Java connector

Read the payment status of a single charge. The [example Flow](examples/io/superdurable/dexconnectors/pingpp/GetChargeStatusFlow.java) uses the static `pingpp` connection and completes on `fetched`.

Set `PINGPP_API_KEY` in the Worker environment using the [connection guide](../README.md). `PINGPP_BASE_URL` can select a trusted proxy. Applications with a loaded Dex project can use `PingPPClient.fromProject` to resolve credentials at call time.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `./gradlew pingPPWorker`. Start `JavaPingPPGetChargeStatus` with input `{"chargeId":"ch_sample123"}`.

Run `./gradlew test dexDevTest` to replay provider responses and verify the example across a Dex retry.
