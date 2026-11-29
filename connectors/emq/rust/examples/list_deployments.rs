// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_emq::{
    ListDeploymentsInput, ListDeploymentsOperation, ListDeploymentsOutput,
    new_list_deployments_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "emq";

// dex:group group-id:deployment-list group-label:"Deployments"
// dex:explanation text:"Complete with the provider's deployments."
struct ReturnDeployments;

impl Step for ReturnDeployments {
    type Input = QueryResult<Option<ListDeploymentsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct DeploymentDirectoryFlow {
    query: QueryStep<ListDeploymentsInput, ListDeploymentsOperation>,
    complete: ReturnDeployments,
}

impl DeploymentDirectoryFlow {
    fn new(operation: ListDeploymentsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDeployments;
        let config = QueryStepConfig::new(
            "ListDeployments",
            StepAnnotations::new("deployment-list", "Deployments", "Read the deployments."),
            operation,
            ConnectionRef::new("emq", CONNECTION_NAME),
            |input: &ListDeploymentsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_deployments_step(config)?,
            complete,
        })
    }
}

impl Flow for DeploymentDirectoryFlow {
    type StartInput = ListDeploymentsInput;

    fn flow_type(&self) -> &'static str {
        "RustEMQDeploymentDirectory"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = DeploymentDirectoryFlow::new(ListDeploymentsOperation::from_project(
        &project,
        CONNECTION_NAME,
    )?)?;
    let registry = Registry::new().register(flow)?;
    let directory = tempfile::tempdir()?;
    let cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
        directory.path(),
        16 << 20,
        1000,
    )?)?);
    let address =
        std::env::var("DEX_FLOW_SERVICE_ADDRESS").unwrap_or_else(|_| "127.0.0.1:8801".into());
    let worker = Worker::try_new(
        registry,
        Arc::clone(&cache),
        WorkerOptions::new().server_address(address),
    )?;
    let result = worker.start();
    cache.close()?;
    result?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use dex_connectors_sdk::dex_sdk::{Client, ClientOptions, FlowStatus};
    use serde_json::json;
    use std::io::Write;
    use std::time::{Duration, SystemTime, UNIX_EPOCH};
    use tiny_http::{Response, Server};

    #[test]
    fn deployment_list_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let server = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let configuration = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"emq","connectionName":"emq","provider":"emq","modulePath":"github.com/superdurable/dex-connectors-library/connectors/emq/go",
            "configuration":{"platformEndpoint":format!("http://{}/public_api/v1",server.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"platform_api_key": "test-platform-key", "platform_api_secret": "test-platform-secret"}
        }]});
        settings.write_all(&serde_json::to_vec(&configuration)?)?;
        let project = dex_connectors_sdk::projectconfig::load_dex_web_project(settings.path())?;
        let new_flow = || -> Result<_, Box<dyn Error>> {
            Ok(DeploymentDirectoryFlow::new(
                ListDeploymentsOperation::from_project(&project, CONNECTION_NAME)?,
            )?)
        };
        let provider = std::thread::spawn(move || {
            for status in [503, 200] {
                let request = server
                    .recv_timeout(Duration::from_secs(30))
                    .expect("local HTTP transport")
                    .expect("Dex provider request");
                assert_eq!(request.method().as_str(), "GET");
                assert_eq!(request.url(), "/public_api/v1/deployments");
                assert_eq!(
                    request
                        .headers()
                        .iter()
                        .find(|h| h.field.equiv("Authorization"))
                        .map(|h| h.value.as_str()),
                    Some("Basic dGVzdC1wbGF0Zm9ybS1rZXk6dGVzdC1wbGF0Zm9ybS1zZWNyZXQ=")
                );
                request.respond(Response::from_string(r#"[{"connections":1000,"tps":1000,"createAt":"2024-11-21 02:51","deploymentID":"mdfba81f","deploymentName":"deployment-mdfba81f","deploymentType":"serverless","platform":"AWS","projectName":"default","region":"N. Virginia (us-east-1)","status":"stopped","version":"v5","private":"private-data"}]"#).with_status_code(status)).expect("reply to Dex Worker");
            }
        });
        let registry = Registry::new().register(new_flow()?)?;
        let directory = tempfile::tempdir()?;
        let cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
            directory.path(),
            16 << 20,
            1000,
        )?)?);
        let address =
            std::env::var("DEX_FLOW_SERVICE_ADDRESS").unwrap_or_else(|_| "127.0.0.1:8801".into());
        let worker = Arc::new(Worker::try_new(
            registry.clone(),
            cache.clone(),
            WorkerOptions::new().server_address(&address),
        )?);
        let client = Client::try_new(
            registry,
            cache.clone(),
            ClientOptions::new().server_address(address),
        )?;
        let running_worker = worker.clone();
        let thread = std::thread::spawn(move || running_worker.start());
        let verification = (|| -> Result<(), Box<dyn Error>> {
            tokio::runtime::Builder::new_current_thread()
                .enable_all()
                .build()?
                .block_on(async {
                    tokio::time::timeout(Duration::from_secs(30), worker.wait_pull_registered())
                        .await
                })??;
            let flow_id = format!(
                "rust-deployment-list-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(&new_flow()?, &flow_id, ListDeploymentsInput::default())?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: ListDeploymentsOutput = result.single_output()?;

            assert_eq!(output.deployments.len(), 1);
            assert_eq!(output.deployments[0].deployment_id, "mdfba81f");
            assert_eq!(output.deployments[0].connections, 1000);
            assert_eq!(output.deployments[0].status, "stopped");

            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        provider.join().expect("provider request assertions");
        verification
    }
}
