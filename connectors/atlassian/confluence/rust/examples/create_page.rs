// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_atlassian_confluence::{
    Client, CreatePageInput, CreatePageOperation, CreatePageOutput, new_create_page_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "confluence";

// dex:group group-id:confluence-pages group-label:"Confluence records"
// dex:explanation text:"Return the page reference from Confluence."
struct ReturnPageReference;

impl Step for ReturnPageReference {
    type Input = MutationResult<Option<CreatePageOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreatePageFlow {
    write: MutationStep<CreatePageInput, CreatePageOperation>,
    complete: ReturnPageReference,
}

impl CreatePageFlow {
    fn new(operation: CreatePageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnPageReference;
        let config = MutationStepConfig::new(
            "CreatePage",
            StepAnnotations::new(
                "confluence-pages",
                "Confluence records",
                "Publish a Confluence page in the selected space.",
            ),
            operation,
            ConnectionRef::new("atlassian", CONNECTION_NAME),
            |input: &CreatePageInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_create_page_step(config)?,
            complete,
        })
    }
}

impl Flow for CreatePageFlow {
    type StartInput = CreatePageInput;

    fn flow_type(&self) -> &'static str {
        "RustConfluenceCreatePage"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreatePageFlow::new(client.create_page())?)
}

#[test]
fn resolves_space_keys_and_finds_an_earlier_create_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connectors_sdk::Rfc3339NanoTimestamp;
    use serde_json::{Value, json};
    use support::fixture::RecordedProvider;

    let mut space_key = RecordedProvider::scenario("createPage-space-key")?;
    let mut exchanges = vec![RecordedProvider::site_lookup()];
    exchanges.append(space_key["exchanges"].as_array_mut().unwrap());
    run_fixture(RecordedProvider::from_exchanges(space_key, exchanges)?)?;

    let unconfirmed = RecordedProvider::scenario("createPage-server-error")?;
    let mut confirmed = RecordedProvider::scenario("createPage-confirmed-prior-send")?;
    let mut reconciled = confirmed["exchanges"][0].take();
    let mut result: Value = serde_json::from_str(reconciled["body"].as_str().unwrap())?;
    result["results"][0]["createdAt"] = json!(Rfc3339NanoTimestamp::now_utc());
    reconciled["body"] = json!(result.to_string());
    run_fixture(RecordedProvider::from_exchanges(
        confirmed,
        vec![
            RecordedProvider::site_lookup(),
            unconfirmed["exchanges"][0].clone(),
            unconfirmed["exchanges"][1].clone(),
            reconciled,
        ],
    )?)
}

#[cfg(test)]
fn run_fixture(fixture: support::fixture::RecordedProvider) -> Result<(), Box<dyn Error>> {
    let client = fixture.client()?;
    let output: CreatePageOutput = support::read_once(
        || CreatePageFlow::new(client.create_page()),
        fixture.input(),
    )?;
    fixture.verify(output);
    Ok(())
}
