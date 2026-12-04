// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_oceanbase::{
    Client, ListInstancesInput, ListInstancesOperation, ListInstancesOutput,
    new_list_instances_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "oceanbase";

/// Start input for the application bound to the connection.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListInstancesRequest {
    #[serde(default)]
    page_number: i64,
    #[serde(default)]
    page_size: i64,
}

// dex:group group-id:oceanbase group-label:"OceanBase"
// dex:explanation text:"Complete the Flow with the selected OceanBase result."
struct CompleteListInstances;

impl Step for CompleteListInstances {
    type Input = QueryResult<Option<ListInstancesOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:oceanbase group-label:"OceanBase"
// dex:explanation text:"List one page of instances in the selected OceanBase Cloud project."
struct PrepareListInstances {
    query: Arc<QueryStep<ListInstancesInput, ListInstancesOperation>>,
}
impl Step for PrepareListInstances {
    type Input = ListInstancesRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let input = ListInstancesInput {
            page_number: request.page_number,
            page_size: request.page_size,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListInstancesInput, ListInstancesOperation>,
        >(&self.query, input))
    }
}

struct ListInstancesFlow {
    start: PrepareListInstances,
    query: Arc<QueryStep<ListInstancesInput, ListInstancesOperation>>,
    complete: CompleteListInstances,
}

impl ListInstancesFlow {
    fn new(operation: ListInstancesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListInstances;
        let config = QueryStepConfig::new(
            "ListInstances",
            StepAnnotations::new(
                "oceanbase",
                "ListInstances",
                "List one page of instances in the selected OceanBase Cloud project.",
            ),
            operation,
            ConnectionRef::new("oceanbase", CONNECTION_NAME),
            |input: &ListInstancesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_instances_step(config)?);
        Ok(Self {
            start: PrepareListInstances {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListInstancesFlow {
    type StartInput = ListInstancesRequest;

    fn flow_type(&self) -> &'static str {
        "RustOceanBaseListInstances"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListInstancesInput, ListInstancesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListInstancesFlow::new(client.list_instances())?)
}

#[test]
fn retries_and_returns_list_instances() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listInstances-listed-md5")?;
    let client = provider.client()?;
    use sha2::{Digest, Sha256};
    let mut nonces = Vec::<[u8; 16]>::new();
    for scenario in [&provider.scenario, &provider.retry_scenario] {
        let mut hash = Sha256::new();
        hash.update(scenario["randomSeed"].as_str().unwrap());
        hash.update([0; 8]);
        let block = hash.finalize();
        nonces.push(block[..16].try_into()?);
        nonces.push(block[16..].try_into()?);
    }
    let result: ListInstancesOutput = support::read_once(
        || {
            let index = std::sync::atomic::AtomicUsize::new(0);
            let nonces = nonces.clone();
            ListInstancesFlow::new(ListInstancesOperation::with_request_sources(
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
