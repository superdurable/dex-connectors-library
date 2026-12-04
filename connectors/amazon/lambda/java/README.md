# Amazon Lambda Java connector

The Java package signs each API request with AWS Signature Version 4. Configure the Dex connection named `amazon-lambda` with a Region and AWS credentials. Include the session token when using temporary credentials. [Lambda connection setup](../README.md)

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [Get function](examples/io/superdurable/dexconnectors/amazonlambda/GetFunctionFlow.java) | `functionName` | Function name and ARN |
| [List functions](examples/io/superdurable/dexconnectors/amazonlambda/ListFunctionsFlow.java) | `marker`, `maxItems` | Function page and continuation marker |
| [Replace description](examples/io/superdurable/dexconnectors/amazonlambda/UpdateFunctionDescriptionFlow.java) | `functionName`, `description` | Updated function name and ARN |
| [Delete function](examples/io/superdurable/dexconnectors/amazonlambda/DeleteFunctionFlow.java) | `functionName` | Confirmation that the function is absent |

A blank marker starts the listing at the beginning. Zero uses the AWS page size. An update replaces the entire description and a blank description clears it. Deletion removes all versions and aliases. If a write may have reached Lambda, a later refusal retries within the Step policy.

The Worker registers all four Flows. From this directory, start it with the Dex project environment configured.

```sh
./gradlew --include-build ../../../../sdkjava lambdaWorker
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex development service for the Worker tests. They use a local Lambda stand-in to exercise signed requests and retries. Live AWS credentials and API calls remain unverified.

```sh
./gradlew --include-build ../../../../sdkjava build dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/amazonlambda/GetFunctionFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/lambda-java-get
```

The Java visualizer currently reports unresolved SDK Step types and completion targets. The Worker tests exercise these paths.
