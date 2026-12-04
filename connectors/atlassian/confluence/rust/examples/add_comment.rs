// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_atlassian_confluence::{
    AddCommentInput, AddCommentOperation, AddCommentOutput, Client, new_add_comment_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "confluence";

// dex:group group-id:confluence-pages group-label:"Confluence records"
// dex:explanation text:"Return the comment reference from Confluence."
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
                "confluence-pages",
                "Confluence records",
                "Add a comment to the selected Confluence page.",
            ),
            operation,
            ConnectionRef::new("atlassian", CONNECTION_NAME),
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
        "RustConfluenceAddComment"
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
fn retries_and_reads_back_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connectors_sdk::Rfc3339NanoTimestamp;
    use serde_json::{Value, json};
    use support::fixture::RecordedProvider;

    run_fixture(RecordedProvider::new("addComment-success", 0)?)?;

    let mut write = RecordedProvider::scenario("addComment-success")?["exchanges"][0].clone();
    write["status"] = json!(500);
    write["body"] = json!("");
    let mut scenario = RecordedProvider::scenario("addComment-confirmed-prior-send")?;
    let mut read = scenario["exchanges"][0].clone();
    let mut comments: Value = serde_json::from_str(read["body"].as_str().unwrap())?;
    let created_at = Rfc3339NanoTimestamp::now_utc();
    let mut current = comments["results"][0].clone();
    current["version"]["createdAt"] = json!(created_at);
    current["body"]["storage"]["value"] = json!("<p><strong>App</strong> roved</p>");
    comments["results"][0]["id"] = json!("700000");
    comments["results"].as_array_mut().unwrap().push(current);
    read["body"] = json!(comments.to_string());
    scenario["expected"]["output"]["createdAt"] = json!(created_at);

    run_fixture(RecordedProvider::from_exchanges(
        scenario,
        vec![RecordedProvider::site_lookup(), write, read],
    )?)
}

#[cfg(test)]
fn run_fixture(fixture: support::fixture::RecordedProvider) -> Result<(), Box<dyn Error>> {
    let client = fixture.client()?;
    let result: AddCommentOutput = support::read_once(
        || AddCommentFlow::new(client.add_comment()),
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
