# Gusto connector for Java

The [Worker](examples/io/superdurable/dexconnectors/gusto/GustoWorker.java) binds the project's `gusto` connection with `GustoClient.fromProject`. Its two Flows use the operation-specific factories on `GustoEmployees`. The [single-employee Flow](examples/io/superdurable/dexconnectors/gusto/GetEmployeeFlow.java) returns an employee. The [list Flow](examples/io/superdurable/dexconnectors/gusto/ListEmployeesFlow.java) returns a page in provider order. Employee UUIDs retain provider casing. A missing personal email is returned as an empty string.

Configure the authorized company, employee read scope and HTTPS redirect URI using the [connector guide](../README.md). The project credential provider resolves credentials at execution time and stores rotated tokens. Refresh requests include the configured redirect URI.

From this directory, run `./gradlew --include-build ../../../sdkjava build`. For Worker integration tests, start `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to the service address, and run `./gradlew --include-build ../../../sdkjava dexDevTest`. With a configured project, run `./gradlew --include-build ../../../sdkjava gustoWorker` to serve both Flows.

Generate and lint the FDG 2.0 definition for each example from this directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/gusto/GetEmployeeFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/gusto-GetEmployeeFlow --open=false
dexcli visualize examples/io/superdurable/dexconnectors/gusto/ListEmployeesFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/gusto-ListEmployeesFlow --open=false
```
