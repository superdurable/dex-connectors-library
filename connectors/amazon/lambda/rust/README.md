# Amazon Lambda Rust connector

The Rust crate signs all four Lambda operations with the AWS SDK's Signature Version 4 implementation. Configure a Dex connection named `amazon-lambda` with the Region, an access key pair, and the session token when using temporary credentials. [Lambda connection setup](../README.md)

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [Get function](examples/get_function.rs) | `functionName` | Function name and ARN |
| [List functions](examples/list_functions.rs) | `marker`, `maxItems` | Page of function identities and the next marker |
| [Replace description](examples/update_function_description.rs) | `functionName`, `description` | Updated function name and ARN |
| [Delete function](examples/delete_function.rs) | `functionName` | `applied: true` when deletion succeeds or absence is confirmed on the first attempt |

A blank marker starts at the beginning. Use zero for the AWS page size. The Flow examples wire the successful branches. An update replaces the entire description. A blank description clears it. Deleting a function removes all its versions and aliases. If a write may already have reached Lambda, an ambiguous refusal retries within the Step policy. Applications can wire the remaining branches if they need to handle those outcomes.

With your Dex project environment configured, start a Worker from this directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' run --locked --example get_function
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex development service for the Worker tests. The tests retry a simulated Lambda 503, validate SigV4 requests, and compare the completed output against Go. The mutation tests also verify that an intervening 403 on a later attempt does not terminate an unresolved write. Testing uses a local stand-in. Live Lambda calls and authorization remain unverified.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' test --locked --all-targets
dexcli visualize examples/get_function.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/lambda-rust-get
```

The Rust visualizer currently reports the SDK Step and its completion target as unresolved. The Worker tests exercise both transitions.
