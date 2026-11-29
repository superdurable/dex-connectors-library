# Submail connector for Java

The [balance Flow](examples/io/superdurable/dexconnectors/submail/GetSMSBalanceFlow.java) calls `getSMSBalance` with an empty input. The result preserves both credit counts as decimal strings, including leading zeros. The Worker retries transient transport failures and HTTP 408, 429, or 5xx responses.

Open **Console > SMS > Create/Manage AppID** on the [SUBMAIL SMS applications page](https://www.mysubmail.com/chs/sms/apps). Save the application's nonsecret AppID and protected AppKey in the `appId` and `appKey` fields of the `submail` project connection. Each request sends an authenticated form to the balance endpoint.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the project connection configured, run `./gradlew --include-build ../../../sdkjava submailWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/submail/GetSMSBalanceFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/submail-java
```
