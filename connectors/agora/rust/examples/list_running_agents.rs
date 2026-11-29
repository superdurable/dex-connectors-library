// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_agora::{
    ListRunningAgentsInput, ListRunningAgentsOperation, RunningAgents, new_list_running_agents_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "agora";

// dex:group group-id:agent-list group-label:"Running agents"
// dex:explanation text:"Complete with the provider's running agents."
struct ReturnAgents;

impl Step for ReturnAgents {
    type Input = QueryResult<Option<RunningAgents>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct AgentDirectoryFlow {
    query: QueryStep<ListRunningAgentsInput, ListRunningAgentsOperation>,
    complete: ReturnAgents,
}

impl AgentDirectoryFlow {
    fn new(operation: ListRunningAgentsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAgents;
        let config = QueryStepConfig::new(
            "ListRunningAgents",
            StepAnnotations::new("agent-list", "Running agents", "Read the running agents."),
            operation,
            ConnectionRef::new("agora", CONNECTION_NAME),
            |input: &ListRunningAgentsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_running_agents_step(config)?,
            complete,
        })
    }
}

impl Flow for AgentDirectoryFlow {
    type StartInput = ListRunningAgentsInput;

    fn flow_type(&self) -> &'static str {
        "RustAgoraAgentDirectory"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = AgentDirectoryFlow::new(ListRunningAgentsOperation::from_project(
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
    fn agent_list_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let server = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let configuration = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"agora","connectionName":"agora","provider":"agora","modulePath":"github.com/superdurable/dex-connectors-library/connectors/agora/go",
            "configuration":{"baseUrl":format!("http://{}",server.server_addr()),"timeout":0,"maxResponseBytes":0},
            "credentials":{"appId": "1234567890abcdef1234567890abcdef", "customerId": "customer-id", "customerSecret": "customer-secret"}
        }]});
        settings.write_all(&serde_json::to_vec(&configuration)?)?;
        let project = dex_connectors_sdk::projectconfig::load_dex_web_project(settings.path())?;
        let new_flow = || -> Result<_, Box<dyn Error>> {
            Ok(AgentDirectoryFlow::new(
                ListRunningAgentsOperation::from_project(&project, CONNECTION_NAME)?,
            )?)
        };
        let provider = std::thread::spawn(move || {
            for status in [503, 200] {
                let request = server
                    .recv_timeout(Duration::from_secs(30))
                    .expect("local HTTP transport")
                    .expect("Dex provider request");
                assert_eq!(request.method().as_str(), "GET");
                assert_eq!(
                    request.url(),
                    "/api/conversational-ai-agent/v2/projects/1234567890abcdef1234567890abcdef/agents"
                );
                assert_eq!(
                    request
                        .headers()
                        .iter()
                        .find(|h| h.field.equiv("Authorization"))
                        .map(|h| h.value.as_str()),
                    Some("Basic Y3VzdG9tZXItaWQ6Y3VzdG9tZXItc2VjcmV0")
                );
                request.respond(Response::from_string(r#"{"data":{"count":1,"list":[{"start_ts":1735035893,"status":"RUNNING","agent_id":"agent-123"}]},"meta":{"cursor":"next","total":2},"status":"ok"}"#).with_status_code(status)).expect("reply to Dex Worker");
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
                "rust-agent-list-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(&new_flow()?, &flow_id, ListRunningAgentsInput::default())?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: RunningAgents = result.single_output()?;

            assert_eq!(output.count, 1);
            assert_eq!(output.agents[0].agent_id, "agent-123");
            assert_eq!(output.agents[0].start_timestamp, 1735035893);
            assert_eq!(output.total, 2);
            assert_eq!(output.cursor, "next");

            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        provider.join().expect("provider request assertions");
        verification
    }
}
