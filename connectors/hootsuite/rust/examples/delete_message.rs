// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_hootsuite::{
    Client, DeleteMessageInput, DeleteMessageOperation, DeletedMessage, new_delete_message_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "hootsuite";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct DeleteMessageRequest {
    id: String,
}

// dex:group group-id:hootsuite group-label:"Hootsuite"
// dex:explanation text:"Complete the Flow with the selected Hootsuite result."
struct CompleteDeleteMessage;

impl Step for CompleteDeleteMessage {
    type Input = MutationResult<Option<DeletedMessage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:hootsuite group-label:"Hootsuite"
// dex:explanation text:"Delete the selected Hootsuite message."
struct PrepareDeleteMessage {
    mutation: Arc<MutationStep<DeleteMessageInput, DeleteMessageOperation>>,
}
impl Step for PrepareDeleteMessage {
    type Input = DeleteMessageRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<DeleteMessageInput, DeleteMessageOperation>,
        >(
            &self.mutation, DeleteMessageInput { id: input.id }
        ))
    }
}

struct DeleteMessageFlow {
    start: PrepareDeleteMessage,
    mutation: Arc<MutationStep<DeleteMessageInput, DeleteMessageOperation>>,
    complete: CompleteDeleteMessage,
}

impl DeleteMessageFlow {
    fn new(operation: DeleteMessageOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteMessage;
        let config = MutationStepConfig::new(
            "DeleteMessage",
            StepAnnotations::new(
                "hootsuite",
                "DeleteMessage",
                "Delete the selected Hootsuite message.",
            ),
            operation,
            ConnectionRef::new("hootsuite", CONNECTION_NAME),
            |input: &DeleteMessageInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let mutation = Arc::new(new_delete_message_step(config)?);
        Ok(Self {
            start: PrepareDeleteMessage {
                mutation: mutation.clone(),
            },
            mutation,
            complete,
        })
    }
}

impl Flow for DeleteMessageFlow {
    type StartInput = DeleteMessageRequest;

    fn flow_type(&self) -> &'static str {
        "RustHootsuiteDeleteMessage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteMessageInput, DeleteMessageOperation>>(&self.mutation)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteMessageFlow::new(client.delete_message())?)
}

#[test]
fn retries_and_returns_delete_message() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("deleteMessage")?;
    let client = provider.client()?;
    let result: DeletedMessage = support::read_once(
        || DeleteMessageFlow::new(client.delete_message()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
