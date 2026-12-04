// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_atlassian_trello::{
    Client, UpdateCardInput, UpdateCardOperation, UpdateCardOutput, new_update_card_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "trello";

// dex:group group-id:trello-cards group-label:"Trello cards"
// dex:explanation text:"Return the updated card from Trello."
struct ReturnReference;

impl Step for ReturnReference {
    type Input = MutationResult<Option<UpdateCardOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateCardFlow {
    write: MutationStep<UpdateCardInput, UpdateCardOperation>,
    complete: ReturnReference,
}

impl UpdateCardFlow {
    fn new(operation: UpdateCardOperation) -> Result<Self, ValidationError> {
        let complete = ReturnReference;
        let config = MutationStepConfig::new(
            "UpdateCard",
            StepAnnotations::new(
                "trello-cards",
                "Trello cards",
                "Update a Trello card and read it back.",
            ),
            operation,
            ConnectionRef::new("trello", CONNECTION_NAME),
            |input: &UpdateCardInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_update_card_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateCardFlow {
    type StartInput = UpdateCardInput;

    fn flow_type(&self) -> &'static str {
        "RustTrelloUpdateCard"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateCardFlow::new(client.update_card())?)
}

#[test]
fn retries_failed_read_back_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("updateCard-success", 1)?;
    let client = fixture.client()?;
    let result: UpdateCardOutput = support::read_once(
        || UpdateCardFlow::new(client.update_card()),
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
