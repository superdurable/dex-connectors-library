# NetEase Yunxin IM user profile

The Go connector performs the current [IM v2 user profile query](https://doc.commsease.com/messaging2/server-apis/TIzNjEzNjc?platform=server). It returns the requested account ID and optional nickname. Email, mobile number, birthday, signature, avatar, gender, and extension are never returned to Dex.

It signs every HTTPS request using the documented [AppKey, Nonce, CurTime, and CheckSum headers](https://doc.commsease.com/messaging2/server-apis/zcwODA3MTU?platform=server). CheckSum is the lowercase hexadecimal SHA-1 digest of `AppSecret + Nonce + CurTime`. The domestic primary host is the default; the backup or overseas host can be configured for an account in that service region.

`getUserProfile` selects `fetched`, `notFound` (provider codes 102404 or 103404), `providerRejected`, `invalidResponse`, or `defect`. Rate limits, transport errors, and temporary provider errors retry. Optional branches fail an example Flow unless wired by an application.

[Run the profile lookup Flow](go/examples/user-profile/README.md). This repository's local mock contains synthetic account data; a live Yunxin account and enabled IM application are required for provider verification.

## Java and Rust

The Java and Rust Workers expose `getUserProfile` on the static `netease` connection. Start either Flow with a unique ID and an input such as `{"accountId":"sample-user"}`. A successful result includes the requested account ID and the user's nickname, which can be empty.

- The [Java Worker](java/examples/io/superdurable/dexconnectors/netease/UserProfileWorker.java) reads `NETEASE_APP_KEY` and `NETEASE_APP_SECRET` from its environment. Run `./gradlew userProfileWorker` from `java/` and start `JavaNetEaseUserProfile`. To use credentials managed by Dex, bind a loaded project with `UserProfile.fromProject(project, "netease")`.
- The [Rust Worker](rust/examples/get_user_profile.rs) loads the connection from the Dex Web project environment. Run `cargo run --example get_user_profile` from `rust/` and start `RustNetEaseUserProfile`.

Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service. Run `./gradlew test dexDevTest` from `java/` and `cargo test --all-targets` from `rust/` to replay the Go recordings and exercise the signed lookup across a Worker retry.

Generate the Flow Definition Graphs from the connector directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/netease/UserProfileWorker.java --language java --schema-version 2.0 --lint app --json --out /tmp/netease-java --open=false
dexcli visualize rust/examples/get_user_profile.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/netease-rust --open=false
```

Dex CLI v1.48.0 reports `step_type_unresolved` for the SDK Query Step and omits the `fetched` transition in both native graphs. The Java analyzer also leaves the Flow start input unresolved. The Worker tests exercise that transition and verify the returned profile. Provider authorization and account access still require verification against a live provider account.
