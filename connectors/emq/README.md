# EMQX Cloud connector

This connector calls the [EMQX Cloud Platform API](https://docs.emqx.com/en/cloud/latest/api/deployment_manage.html) `GET /deployments` endpoint. It lists deployments visible to a Platform API key's selected projects and returns IDs, names, plans, capacity, project, region, status, version, provider, and creation time. The response is bounded by `maxResponseBytes` (1 MiB by default). The provider limits this endpoint to 60 calls per 60 minutes.

## Connection

Sign in to the [EMQX Cloud Console](https://cloud.emqx.com/console/) as a Root User or Administrator. Open **Settings > Platform API Key**, create a key with **Deployment Management** functionality and only the project scopes needed, then copy the Platform API Key and Secret shown once into the corresponding Dex secret fields. Copy the Platform API endpoint ending in `/public_api/v1` to `platformEndpoint`. It must be an absolute HTTPS URL with no URL credentials, query, fragment, or trailing slash. Do not use a Broker Deployment App ID or App Secret. Revoke the key on the same Console page.

## Go

The [deployment list example](go/examples/deployment-list/) runs a Worker with static Dex Web connection name `emq`. The Flow uses `emq.NewListDeploymentsStep` and completes on `listed`. Other branches are optional and fail the Flow unless wired to a business response. Transient transport failures, HTTP 408/429, and 5xx retry under the default Query policy.

No live EMQX Cloud key is bundled. The mock example exercises the actual Dex Worker and Server; a real provider call requires saving your own connection in Dex Web.

## Python

The [Python deployment list example](python/examples/deployment_list/) uses the same static connection and verifies retry through a real Dex Worker and Client. The package replays the Go-recorded provider scenarios. Live EMQX Cloud authorization and deployment data remain unverified without a user-controlled connection.

The [TypeScript deployment-list Flow](typescript/examples/basic/) uses the same static connection. Its package replays Go-recorded HTTP scenarios and verifies 503 retry through a real Dex Worker and Client.

## Java and Rust

The [Java Worker](java/examples/io/superdurable/dexconnectors/emq/DeploymentDirectoryWorker.java) reads `EMQX_PLATFORM_ENDPOINT`, `EMQX_PLATFORM_API_KEY`, and `EMQX_PLATFORM_API_SECRET` from its environment. Run `./gradlew deploymentDirectoryWorker` from `java/`. A host with a loaded Dex project can bind its connection with `DeploymentDirectory.fromProject(project, "emq")`.

The [Rust Worker](rust/examples/list_deployments.rs) loads the `emq` connection from the Dex project environment. Run `cargo run --example list_deployments` from `rust/`. Both Workers honor `DEX_FLOW_SERVICE_ADDRESS`. Start `JavaEMQDeploymentDirectory` or `RustEMQDeploymentDirectory` with a unique Flow ID and an empty JSON object to read the list of scoped deployments.

Generate the strict Flow Definition Graphs from the connector directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/emq/DeploymentDirectoryWorker.java --language java --schema-version 2.0 --lint app --json --out /tmp/emq-java --open=false
dexcli visualize rust/examples/list_deployments.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/emq-rust --open=false
```

Dex CLI v1.48.0 reports `step_type_unresolved` for the SDK’s `QueryStep` and omits the `listed` transition from the Java and Rust graphs. The integration tests verify that transition by reading the completed Flow result.

With a local Dex service running, `./gradlew test dexDevTest` from `java/` and `cargo test --all-targets` from `rust/` replay Go-recorded scenarios and exercise the example Worker and Client through a provider retry. A live listing requires an authorized EMQX Cloud project.
