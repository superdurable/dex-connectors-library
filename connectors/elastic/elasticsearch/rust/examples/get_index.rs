// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_elastic_elasticsearch::{
    Client, GetIndexOperation, IndexDetails, IndexNameInput, new_get_index_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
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
struct CompleteGetIndex;

impl Step for CompleteGetIndex {
    type Input = QueryResult<Option<IndexDetails>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:elasticsearch group-label:"Elasticsearch"
// dex:explanation text:"Read metadata for one concrete index."
struct PrepareRequest {
    query: Arc<QueryStep<IndexNameInput, GetIndexOperation>>,
}
impl Step for PrepareRequest {
    type Input = Request;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<IndexNameInput, GetIndexOperation>,
        >(
            &self.query,
            IndexNameInput {
                index: request.index,
            },
        ))
    }
}

struct GetIndexFlow {
    start: PrepareRequest,
    query: Arc<QueryStep<IndexNameInput, GetIndexOperation>>,
    complete: CompleteGetIndex,
}

impl GetIndexFlow {
    fn new(operation: GetIndexOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetIndex;
        let config = QueryStepConfig::new(
            "GetIndex",
            StepAnnotations::new(
                "elasticsearch",
                "GetIndex",
                "Read metadata for one concrete index.",
            ),
            operation,
            ConnectionRef::new("elasticsearch", CONNECTION_NAME),
            |input: &IndexNameInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_index_step(config)?);
        Ok(Self {
            start: PrepareRequest {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetIndexFlow {
    type StartInput = Request;

    fn flow_type(&self) -> &'static str {
        "RustElasticsearchGetIndex"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<IndexNameInput, GetIndexOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetIndexFlow::new(client.get_index())?)
}

#[test]
fn retries_and_returns_get_index() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new("getIndex")?);
    let client = provider.client()?;
    let result: IndexDetails = support::read_once(
        || GetIndexFlow::new(client.get_index()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
