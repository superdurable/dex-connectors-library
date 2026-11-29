# Agora Conversational AI connector

The `listRunningAgents` Query in Go, Python, TypeScript, Java, and Rust calls Agora's [documented agent list endpoint](https://docs.agora.io/en/api-reference/api-ref/conversational-ai/list). It reads one page of currently running Conversational AI agents from the preceding two hours, using the provider's default 20-item limit. The output contains each agent ID, status, start timestamp in Unix seconds, page count, total, and cursor. This is an account observation and does not start or stop agents.

## Configure Dex Web Connections

At [Agora Console](https://console.agora.io), open **Projects**, select a project, then open its **Credentials** panel. Copy the 32-character App ID to `appId`. From the account menu at the bottom of the sidebar, open **RESTful API Keys**, create a key and download it once. Enter the downloaded **Key** as `customerId` and **Secret** as `customerSecret`. The latter is a secret Dex credential. Agora [requires Basic authentication](https://docs.agora.io/en/api-reference/api-ref/rtc/authentication) for these credentials. Leave `baseUrl`, `timeout`, and `maxResponseBytes` blank for their displayed defaults.

A missing or invalid local credential selects optional `defect`. Definite HTTP 4xx rejection selects optional `providerRejected`. HTTP 429, HTTP 5xx and transport failures retry. Malformed or oversized JSON selects optional `invalidResponse`. The example leaves optional branches unwired, so these outcomes fail the Flow.

The runnable example is in [`go/examples/agent-list`](go/examples/agent-list). Tests exercise a local HTTP provider and a real Dex stack with the generated mock. Live Agora authorization and current agent discovery remain unverified without a user-controlled project.

## Python

The [Python package](python/README.md) implements `listRunningAgents` with a
runnable Dex Flow and Go-recorded provider conformance scenarios.

## TypeScript

The [TypeScript package](typescript/README.md) implements the same `listRunningAgents` Query with Go-recorded conformance scenarios and a runnable Dex Flow.

## Java and Rust

The [Java Worker](java/examples/io/superdurable/dexconnectors/agora/AgentDirectoryWorker.java) reads `AGORA_APP_ID`, `AGORA_CUSTOMER_ID`, and `AGORA_CUSTOMER_SECRET` from its environment. With these set, run `./gradlew agentDirectoryWorker` from `java/`. A host that already loads a Dex project can bind its connection with `AgentDirectory.fromProject(project, "agora")`.

The [Rust Worker](rust/examples/list_running_agents.rs) loads the `agora` connection from the Dex project environment. Run `cargo run --example list_running_agents` from `rust/`. Both Workers use `DEX_FLOW_SERVICE_ADDRESS` when set. Start `JavaAgoraAgentDirectory` or `RustAgoraAgentDirectory` with a unique Flow ID and an empty JSON object. The result includes the agents, page count, total, and next-page cursor.

Run these commands from the connector directory to verify both Flow Definition Graphs.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/agora/AgentDirectoryWorker.java --language java --schema-version 2.0 --lint app --json --out /tmp/agora-java --open=false
dexcli visualize rust/examples/list_running_agents.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/agora-rust --open=false
```

Dex CLI v1.48.0 reports `step_type_unresolved` for the SDK’s `QueryStep` and omits the `listed` transition from the Java and Rust graphs. The integration tests verify that transition by reading the completed Flow result.

With a local Dex service running, use `./gradlew test dexDevTest` from `java/` and `cargo test --all-targets` from `rust/`. The tests replay Go-recorded responses and run each example through a transient provider failure on a real Dex Worker. Live project authorization and agent discovery still require an Agora account.
