// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_atlassian_trello::{
    Client, CreateCardInput, CreateCardOperation, CreateCardOutput, new_create_card_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "trello";

// dex:group group-id:trello-cards group-label:"Trello cards"
// dex:explanation text:"Return the card reference from Trello."
struct ReturnReference;

impl Step for ReturnReference {
    type Input = MutationResult<Option<CreateCardOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateCardFlow {
    write: MutationStep<CreateCardInput, CreateCardOperation>,
    complete: ReturnReference,
}

impl CreateCardFlow {
    fn new(operation: CreateCardOperation) -> Result<Self, ValidationError> {
        let complete = ReturnReference;
        let config = MutationStepConfig::new(
            "CreateCard",
            StepAnnotations::new(
                "trello-cards",
                "Trello cards",
                "Create a card in the selected Trello list.",
            ),
            operation,
            ConnectionRef::new("trello", CONNECTION_NAME),
            |input: &CreateCardInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_create_card_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateCardFlow {
    type StartInput = CreateCardInput;

    fn flow_type(&self) -> &'static str {
        "RustTrelloCreateCard"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateCardFlow::new(client.create_card())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("createCard-success", 0)?;
    let client = fixture.client()?;
    let result: CreateCardOutput = support::read_once(
        || CreateCardFlow::new(client.create_card()),
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
