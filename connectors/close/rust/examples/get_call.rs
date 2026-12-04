// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    CallActivity, Client, GetCallInput, GetCallOperation, new_get_call_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "close";

/// Start input for the Close query.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetCallRequest {
    call_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteGetCall;

impl Step for CompleteGetCall {
    type Input = QueryResult<Option<CallActivity>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the selected call from Close."
struct PrepareGetCall {
    query: Arc<QueryStep<GetCallInput, GetCallOperation>>,
}
impl Step for PrepareGetCall {
    type Input = GetCallRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = GetCallInput {
            call_id: input.call_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetCallInput, GetCallOperation>,
        >(&self.query, query_input))
    }
}

struct GetCallFlow {
    start: PrepareGetCall,
    query: Arc<QueryStep<GetCallInput, GetCallOperation>>,
    complete: CompleteGetCall,
}

impl GetCallFlow {
    fn new(operation: GetCallOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetCall;
        let config = QueryStepConfig::new(
            "GetCall",
            StepAnnotations::new("close", "GetCall", "Read the selected call from Close."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &GetCallInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_call_step(config)?);
        Ok(Self {
            start: PrepareGetCall {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetCallFlow {
    type StartInput = GetCallRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseGetCall"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetCallInput, GetCallOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCallFlow::new(client.get_call())?)
}

#[test]
fn retries_and_returns_get_call() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("getCall")?;
    let client = provider.client()?;
    let result: CallActivity = support::read_once(
        || GetCallFlow::new(client.get_call()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
