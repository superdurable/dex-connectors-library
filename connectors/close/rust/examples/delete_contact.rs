// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, DeleteContactInput, DeleteContactOperation, DeletedContact, new_delete_contact_step,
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
struct DeleteContactRequest {
    contact_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteDeleteContact;

impl Step for CompleteDeleteContact {
    type Input = MutationResult<Option<DeletedContact>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Delete the selected Close contact."
struct PrepareDeleteContact {
    deletion: Arc<MutationStep<DeleteContactInput, DeleteContactOperation>>,
}
impl Step for PrepareDeleteContact {
    type Input = DeleteContactRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let deletion_input = DeleteContactInput {
            contact_id: input.contact_id,
        };
        Ok(StepDecision::go_to::<
            MutationStep<DeleteContactInput, DeleteContactOperation>,
        >(&self.deletion, deletion_input))
    }
}

struct DeleteContactFlow {
    start: PrepareDeleteContact,
    deletion: Arc<MutationStep<DeleteContactInput, DeleteContactOperation>>,
    complete: CompleteDeleteContact,
}

impl DeleteContactFlow {
    fn new(operation: DeleteContactOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteContact;
        let config = MutationStepConfig::new(
            "DeleteContact",
            StepAnnotations::new(
                "close",
                "DeleteContact",
                "Delete the selected Close contact.",
            ),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &DeleteContactInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let deletion = Arc::new(new_delete_contact_step(config)?);
        Ok(Self {
            start: PrepareDeleteContact {
                deletion: deletion.clone(),
            },
            deletion,
            complete,
        })
    }
}

impl Flow for DeleteContactFlow {
    type StartInput = DeleteContactRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseDeleteContact"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteContactInput, DeleteContactOperation>>(&self.deletion)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteContactFlow::new(client.delete_contact())?)
}

#[test]
fn retries_and_returns_delete_contact() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("deleteContact")?;
    let client = provider.client()?;
    let result: DeletedContact = support::read_once(
        || DeleteContactFlow::new(client.delete_contact()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
