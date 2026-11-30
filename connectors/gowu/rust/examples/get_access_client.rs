// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_gowu::{
    AccessClientResult, Client, GetAccessClientInput, GetAccessClientOperation,
    new_get_access_client_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "gowu";

/// Start input for the application bound to the connection.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ApplicationRequest {}

// dex:group group-id:gowu group-label:"Gowu"
// dex:explanation text:"Complete the Flow with the selected Gowu result."
struct CompleteGetAccessClient;

impl Step for CompleteGetAccessClient {
    type Input = QueryResult<Option<AccessClientResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:gowu group-label:"Gowu"
// dex:explanation text:"Request metadata for the connected Gowu application."
struct PrepareGetAccessClient {
    query: Arc<QueryStep<GetAccessClientInput, GetAccessClientOperation>>,
}
impl Step for PrepareGetAccessClient {
    type Input = ApplicationRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let input = GetAccessClientInput {};
        Ok(StepDecision::go_to::<
            QueryStep<GetAccessClientInput, GetAccessClientOperation>,
        >(&self.query, input))
    }
}

struct GetAccessClientFlow {
    start: PrepareGetAccessClient,
    query: Arc<QueryStep<GetAccessClientInput, GetAccessClientOperation>>,
    complete: CompleteGetAccessClient,
}

impl GetAccessClientFlow {
    fn new(operation: GetAccessClientOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetAccessClient;
        let config = QueryStepConfig::new(
            "GetAccessClient",
            StepAnnotations::new(
                "gowu",
                "GetAccessClient",
                "Read the application information.",
            ),
            operation,
            ConnectionRef::new("gowu", CONNECTION_NAME),
            |input: &GetAccessClientInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_access_client_step(config)?);
        Ok(Self {
            start: PrepareGetAccessClient {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetAccessClientFlow {
    type StartInput = ApplicationRequest;

    fn flow_type(&self) -> &'static str {
        "RustGowuGetAccessClient"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetAccessClientInput, GetAccessClientOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetAccessClientFlow::new(client.get_access_client())?)
}

#[test]
fn retries_and_returns_get_access_client() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: AccessClientResult = support::read_once(
        || GetAccessClientFlow::new(client.get_access_client()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
