// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, DeleteLeadInput, DeleteLeadOperation, DeletedLead, new_delete_lead_step,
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
struct DeleteLeadRequest {
    lead_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteDeleteLead;

impl Step for CompleteDeleteLead {
    type Input = MutationResult<Option<DeletedLead>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Delete the selected Close lead."
struct PrepareDeleteLead {
    deletion: Arc<MutationStep<DeleteLeadInput, DeleteLeadOperation>>,
}
impl Step for PrepareDeleteLead {
    type Input = DeleteLeadRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let deletion_input = DeleteLeadInput {
            lead_id: input.lead_id,
        };
        Ok(StepDecision::go_to::<
            MutationStep<DeleteLeadInput, DeleteLeadOperation>,
        >(&self.deletion, deletion_input))
    }
}

struct DeleteLeadFlow {
    start: PrepareDeleteLead,
    deletion: Arc<MutationStep<DeleteLeadInput, DeleteLeadOperation>>,
    complete: CompleteDeleteLead,
}

impl DeleteLeadFlow {
    fn new(operation: DeleteLeadOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteLead;
        let config = MutationStepConfig::new(
            "DeleteLead",
            StepAnnotations::new("close", "DeleteLead", "Delete the selected Close lead."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &DeleteLeadInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let deletion = Arc::new(new_delete_lead_step(config)?);
        Ok(Self {
            start: PrepareDeleteLead {
                deletion: deletion.clone(),
            },
            deletion,
            complete,
        })
    }
}

impl Flow for DeleteLeadFlow {
    type StartInput = DeleteLeadRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseDeleteLead"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteLeadInput, DeleteLeadOperation>>(&self.deletion)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteLeadFlow::new(client.delete_lead())?)
}

#[test]
fn retries_and_returns_delete_lead() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("deleteLead")?;
    let client = provider.client()?;
    let result: DeletedLead = support::read_once(
        || DeleteLeadFlow::new(client.delete_lead()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
