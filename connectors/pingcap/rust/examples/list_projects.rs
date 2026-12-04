// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pingcap::{
    Client, ListProjectsInput, ListProjectsOperation, ListProjectsOutput, new_list_projects_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "pingcap";

/// Start input for the application bound to the connection.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListProjectsRequest {
    #[serde(default)]
    page: i64,
    #[serde(default)]
    page_size: i64,
}

// dex:group group-id:pingcap group-label:"PingCAP"
// dex:explanation text:"Complete the Flow with the selected PingCAP result."
struct CompleteListProjects;

impl Step for CompleteListProjects {
    type Input = QueryResult<Option<ListProjectsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:pingcap group-label:"PingCAP"
// dex:explanation text:"List one page of projects visible to the TiDB Cloud key."
struct PrepareListProjects {
    query: Arc<QueryStep<ListProjectsInput, ListProjectsOperation>>,
}
impl Step for PrepareListProjects {
    type Input = ListProjectsRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let input = ListProjectsInput {
            page: request.page,
            page_size: request.page_size,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListProjectsInput, ListProjectsOperation>,
        >(&self.query, input))
    }
}

struct ListProjectsFlow {
    start: PrepareListProjects,
    query: Arc<QueryStep<ListProjectsInput, ListProjectsOperation>>,
    complete: CompleteListProjects,
}

impl ListProjectsFlow {
    fn new(operation: ListProjectsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListProjects;
        let config = QueryStepConfig::new(
            "ListProjects",
            StepAnnotations::new(
                "pingcap",
                "ListProjects",
                "List one page of projects visible to the TiDB Cloud key.",
            ),
            operation,
            ConnectionRef::new("pingcap", CONNECTION_NAME),
            |input: &ListProjectsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_projects_step(config)?);
        Ok(Self {
            start: PrepareListProjects {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListProjectsFlow {
    type StartInput = ListProjectsRequest;

    fn flow_type(&self) -> &'static str {
        "RustPingCAPListProjects"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListProjectsInput, ListProjectsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListProjectsFlow::new(client.list_projects())?)
}

#[test]
fn retries_and_returns_list_projects() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listProjects-listed")?;
    let client = provider.client()?;
    use sha2::{Digest, Sha256};
    let mut nonces = Vec::<[u8; 16]>::new();
    for scenario in [&provider.scenario, &provider.retry_scenario] {
        let mut hash = Sha256::new();
        hash.update(scenario["randomSeed"].as_str().unwrap());
        hash.update([0; 8]);
        let block = hash.finalize();
        nonces.push(block[..16].try_into()?);
    }
    let result: ListProjectsOutput = support::read_once(
        || {
            let index = std::sync::atomic::AtomicUsize::new(0);
            let nonces = nonces.clone();
            ListProjectsFlow::new(ListProjectsOperation::with_request_sources(
                client.clone(),
                std::time::SystemTime::now,
                move || {
                    nonces
                        .get(index.fetch_add(1, std::sync::atomic::Ordering::SeqCst))
                        .copied()
                },
            ))
        },
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 4);
    Ok(())
}
