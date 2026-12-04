// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, DeleteEmailInput, DeleteEmailOperation, DeletedEmail, new_delete_email_step,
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
struct DeleteEmailRequest {
    email_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteDeleteEmail;

impl Step for CompleteDeleteEmail {
    type Input = MutationResult<Option<DeletedEmail>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Delete the selected Close email."
struct PrepareDeleteEmail {
    deletion: Arc<MutationStep<DeleteEmailInput, DeleteEmailOperation>>,
}
impl Step for PrepareDeleteEmail {
    type Input = DeleteEmailRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let deletion_input = DeleteEmailInput {
            email_id: input.email_id,
        };
        Ok(StepDecision::go_to::<
            MutationStep<DeleteEmailInput, DeleteEmailOperation>,
        >(&self.deletion, deletion_input))
    }
}

struct DeleteEmailFlow {
    start: PrepareDeleteEmail,
    deletion: Arc<MutationStep<DeleteEmailInput, DeleteEmailOperation>>,
    complete: CompleteDeleteEmail,
}

impl DeleteEmailFlow {
    fn new(operation: DeleteEmailOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteEmail;
        let config = MutationStepConfig::new(
            "DeleteEmail",
            StepAnnotations::new("close", "DeleteEmail", "Delete the selected Close email."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &DeleteEmailInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let deletion = Arc::new(new_delete_email_step(config)?);
        Ok(Self {
            start: PrepareDeleteEmail {
                deletion: deletion.clone(),
            },
            deletion,
            complete,
        })
    }
}

impl Flow for DeleteEmailFlow {
    type StartInput = DeleteEmailRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseDeleteEmail"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteEmailInput, DeleteEmailOperation>>(&self.deletion)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteEmailFlow::new(client.delete_email())?)
}

#[test]
fn retries_and_returns_delete_email() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("deleteEmail")?;
    let client = provider.client()?;
    let result: DeletedEmail = support::read_once(
        || DeleteEmailFlow::new(client.delete_email()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
