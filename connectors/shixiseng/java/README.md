# Shixiseng connector for Java

The [industry Flow](examples/io/superdurable/dexconnectors/shixiseng/ListIndustriesFlow.java) runs `listIndustries` with an empty input and returns the industry labels under `industries`. Labels containing either credential, the signature, or the Authorization header select `invalidResponse`.

Use [Shixiseng merchant onboarding](https://open.shixiseng.com/) to obtain an APP_ID and APP_SECRET and allowlist the Worker's outbound IP address. Save them in the protected `appID` and `appSecret` fields of the `shixiseng` project connection. Each attempt signs a new GET request. HTTP 408, 429, 5xx, and provider code 300 request a retry. Other HTTP refusals and provider rejection codes select `providerRejected`.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the project connection configured, run `./gradlew --include-build ../../../sdkjava shixisengWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/shixiseng/ListIndustriesFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/shixiseng-java
```
