// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_asana::{
    AddCommentInput, AddCommentOperation, AddCommentOutput, Client, new_add_comment_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "asana";

// dex:group group-id:asana group-label:"Asana"
// dex:explanation text:"Return the addComment result."
struct ReturnAddedComment;

impl Step for ReturnAddedComment {
    type Input = MutationResult<Option<AddCommentOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct AddCommentFlow {
    write: MutationStep<AddCommentInput, AddCommentOperation>,
    complete: ReturnAddedComment,
}

impl AddCommentFlow {
    fn new(operation: AddCommentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAddedComment;
        let config = MutationStepConfig::new(
            "AddComment",
            StepAnnotations::new(
                "asana",
                "Asana",
                "Add a plain-text comment and return its confirmed story.",
            ),
            operation,
            ConnectionRef::new("asana", CONNECTION_NAME),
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
        "RustAsanaAddComment"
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
fn recovers_accepted_id_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("addComment")?;
    let client = fixture.client()?;
    let result: AddCommentOutput = support::run_flow(
        || AddCommentFlow::new(client.add_comment()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
