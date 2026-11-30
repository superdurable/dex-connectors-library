// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, DeleteOpportunityInput, DeleteOpportunityOperation, DeletedOpportunity,
    new_delete_opportunity_step,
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
struct DeleteOpportunityRequest {
    opportunity_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteDeleteOpportunity;

impl Step for CompleteDeleteOpportunity {
    type Input = MutationResult<Option<DeletedOpportunity>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Delete the selected Close opportunity."
struct PrepareDeleteOpportunity {
    deletion: Arc<MutationStep<DeleteOpportunityInput, DeleteOpportunityOperation>>,
}
impl Step for PrepareDeleteOpportunity {
    type Input = DeleteOpportunityRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let deletion_input = DeleteOpportunityInput {
            opportunity_id: input.opportunity_id,
        };
        Ok(StepDecision::go_to::<
            MutationStep<DeleteOpportunityInput, DeleteOpportunityOperation>,
        >(&self.deletion, deletion_input))
    }
}

struct DeleteOpportunityFlow {
    start: PrepareDeleteOpportunity,
    deletion: Arc<MutationStep<DeleteOpportunityInput, DeleteOpportunityOperation>>,
    complete: CompleteDeleteOpportunity,
}

impl DeleteOpportunityFlow {
    fn new(operation: DeleteOpportunityOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteOpportunity;
        let config = MutationStepConfig::new(
            "DeleteOpportunity",
            StepAnnotations::new(
                "close",
                "DeleteOpportunity",
                "Delete the selected Close opportunity.",
            ),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &DeleteOpportunityInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let deletion = Arc::new(new_delete_opportunity_step(config)?);
        Ok(Self {
            start: PrepareDeleteOpportunity {
                deletion: deletion.clone(),
            },
            deletion,
            complete,
        })
    }
}

impl Flow for DeleteOpportunityFlow {
    type StartInput = DeleteOpportunityRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseDeleteOpportunity"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteOpportunityInput, DeleteOpportunityOperation>>(&self.deletion)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteOpportunityFlow::new(client.delete_opportunity())?)
}

#[test]
fn retries_and_returns_delete_opportunity() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("deleteOpportunity")?;
    let client = provider.client()?;
    let result: DeletedOpportunity = support::read_once(
        || DeleteOpportunityFlow::new(client.delete_opportunity()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
