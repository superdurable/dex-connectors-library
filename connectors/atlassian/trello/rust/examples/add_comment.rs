// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_atlassian_trello::{
    AddCommentInput, AddCommentOperation, AddCommentOutput, Client, new_add_comment_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "trello";

// dex:group group-id:trello-cards group-label:"Trello cards"
// dex:explanation text:"Return the comment reference from Trello."
struct ReturnReference;

impl Step for ReturnReference {
    type Input = MutationResult<Option<AddCommentOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct AddCommentFlow {
    write: MutationStep<AddCommentInput, AddCommentOperation>,
    complete: ReturnReference,
}

impl AddCommentFlow {
    fn new(operation: AddCommentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnReference;
        let config = MutationStepConfig::new(
            "AddComment",
            StepAnnotations::new(
                "trello-cards",
                "Trello cards",
                "Add a comment to the selected Trello card.",
            ),
            operation,
            ConnectionRef::new("trello", CONNECTION_NAME),
            |input: &AddCommentInput| input.clone(),
            BTreeMap::from([("added".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_add_comment_step(config)?,
            complete,
        })
    }
}

impl Flow for AddCommentFlow {
    type StartInput = AddCommentInput;

    fn flow_type(&self) -> &'static str {
        "RustTrelloAddComment"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(AddCommentFlow::new(client.add_comment())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("addComment-success", 0)?;
    let client = fixture.client()?;
    let result: AddCommentOutput = support::read_once(
        || AddCommentFlow::new(client.add_comment()),
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
