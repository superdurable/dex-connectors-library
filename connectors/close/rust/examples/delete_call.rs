// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, DeleteCallInput, DeleteCallOperation, DeletedCall, new_delete_call_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "close";

/// Start input for the Close deletion.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct DeleteCallRequest {
    call_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteDeleteCall;

impl Step for CompleteDeleteCall {
    type Input = MutationResult<Option<DeletedCall>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Delete the selected Close call."
struct PrepareDeleteCall {
    deletion: Arc<MutationStep<DeleteCallInput, DeleteCallOperation>>,
}
impl Step for PrepareDeleteCall {
    type Input = DeleteCallRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let deletion_input = DeleteCallInput {
            call_id: input.call_id,
        };
        Ok(StepDecision::go_to::<
            MutationStep<DeleteCallInput, DeleteCallOperation>,
        >(&self.deletion, deletion_input))
    }
}

struct DeleteCallFlow {
    start: PrepareDeleteCall,
    deletion: Arc<MutationStep<DeleteCallInput, DeleteCallOperation>>,
    complete: CompleteDeleteCall,
}

impl DeleteCallFlow {
    fn new(operation: DeleteCallOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteCall;
        let config = MutationStepConfig::new(
            "DeleteCall",
            StepAnnotations::new("close", "DeleteCall", "Delete the selected Close call."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &DeleteCallInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let deletion = Arc::new(new_delete_call_step(config)?);
        Ok(Self {
            start: PrepareDeleteCall {
                deletion: deletion.clone(),
            },
            deletion,
            complete,
        })
    }
}

impl Flow for DeleteCallFlow {
    type StartInput = DeleteCallRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseDeleteCall"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteCallInput, DeleteCallOperation>>(&self.deletion)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteCallFlow::new(client.delete_call())?)
}

#[test]
fn retries_and_returns_delete_call() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("deleteCall")?;
    let client = provider.client()?;
    let result: DeletedCall = support::read_once(
        || DeleteCallFlow::new(client.delete_call()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
