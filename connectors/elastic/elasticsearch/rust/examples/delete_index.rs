// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_elastic_elasticsearch::{
    Client, DeleteIndexOperation, IndexNameInput, IndexResult, new_delete_index_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "elasticsearch";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct Request {
    /// Concrete lowercase index name.
    index: String,
}

// dex:group group-id:elasticsearch group-label:"Elasticsearch"
// dex:explanation text:"Complete the Flow with the selected Elasticsearch result."
struct CompleteDeleteIndex;

impl Step for CompleteDeleteIndex {
    type Input = MutationResult<Option<IndexResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:elasticsearch group-label:"Elasticsearch"
// dex:explanation text:"Ensure the index is absent."
struct PrepareRequest {
    query: Arc<MutationStep<IndexNameInput, DeleteIndexOperation>>,
}
impl Step for PrepareRequest {
    type Input = Request;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<IndexNameInput, DeleteIndexOperation>,
        >(
            &self.query,
            IndexNameInput {
                index: request.index,
            },
        ))
    }
}

struct DeleteIndexFlow {
    start: PrepareRequest,
    query: Arc<MutationStep<IndexNameInput, DeleteIndexOperation>>,
    complete: CompleteDeleteIndex,
}

impl DeleteIndexFlow {
    fn new(operation: DeleteIndexOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteIndex;
        let config = MutationStepConfig::new(
            "DeleteIndex",
            StepAnnotations::new(
                "elasticsearch",
                "DeleteIndex",
                "Ensure the index is absent.",
            ),
            operation,
            ConnectionRef::new("elasticsearch", CONNECTION_NAME),
            |input: &IndexNameInput| input.clone(),
            BTreeMap::from([("absent".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_delete_index_step(config)?);
        Ok(Self {
            start: PrepareRequest {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for DeleteIndexFlow {
    type StartInput = Request;

    fn flow_type(&self) -> &'static str {
        "RustElasticsearchDeleteIndex"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<IndexNameInput, DeleteIndexOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteIndexFlow::new(client.delete_index())?)
}

#[test]
fn retries_and_returns_delete_index() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new("deleteIndex")?);
    let client = provider.client()?;
    let result: IndexResult = support::read_once(
        || DeleteIndexFlow::new(client.delete_index()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
