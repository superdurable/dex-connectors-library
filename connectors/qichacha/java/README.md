# Qichacha Java connector

Look up a mainland enterprise by its exact name or unified social credit code. The result contains its registered name, credit code when available, and registration status. The application must have API 410 entitlement. The connector signs each lookup with the application key, signing secret and current Unix timestamp. Each attempt may be billed.

The [example Flow](examples/io/superdurable/dexconnectors/qichacha/GetEnterpriseBasicDetailsFlow.java) uses the `qichacha` connection, completes on `fetched` and leaves the other branches unwired. Follow the [connection guide](../README.md#configure-the-java-and-rust-examples-in-dex-web) to save the provider credentials. The Worker resolves them on each attempt. Supply the hosted project’s `DEX_PROJECT_*` settings to the Java Worker.

With Dex running and `DEX_FLOW_SERVICE_ADDRESS` set, start the Worker from this directory.

```sh
./gradlew qichachaWorker
```

Start `JavaQichachaGetEnterpriseBasicDetails` with `{"keyword":"示例科技有限公司"}`. Generate its FDG 2.0 graph and run the provider and Worker tests from this checkout.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/qichacha/GetEnterpriseBasicDetailsFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/qichacha-java-flow
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest
```

The tests check Go-recorded requests and outcomes. The Worker example completes against a local provider after a retry on a real Dex service. Live authorization and billing are unverified.
