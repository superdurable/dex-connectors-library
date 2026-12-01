# Amazon Lambda Rust connector

The Rust crate signs `getFunction` and `listFunctions` requests with the AWS SDK's Signature Version 4 implementation. Configure a Dex connection named `amazon-lambda` with the Region, an access key pair, and the session token when using temporary credentials. [Lambda connection setup](../README.md)

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [Get function](examples/get_function.rs) | `functionName` | Function name and ARN |
| [List functions](examples/list_functions.rs) | `marker`, `maxItems` | Page of function identities and the next marker |

A blank marker starts at the beginning. Use zero for the AWS page size. The Flow examples wire the successful branches. Applications can wire the remaining branches if they need to handle those outcomes.

With your Dex project environment configured, start a Worker from this directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' run --locked --example get_function
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex development service for the Worker tests. They retry a simulated Lambda 503, validate the signed request, and compare the completed output against the recorded Go result.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' test --locked --all-targets
dexcli visualize examples/get_function.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/lambda-rust-get
```

The Rust visualizer currently reports the SDK Step and its completion target as unresolved. The Worker tests exercise both transitions.
