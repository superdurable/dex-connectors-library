// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_atlassian_confluence::{
    Client, UpdatePageInput, UpdatePageOperation, UpdatePageOutput, new_update_page_step,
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
    type Input = MutationResult<Option<UpdatePageOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdatePageFlow {
    write: MutationStep<UpdatePageInput, UpdatePageOperation>,
    complete: ReturnPageReference,
}

impl UpdatePageFlow {
    fn new(operation: UpdatePageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnPageReference;
        let config = MutationStepConfig::new(
            "UpdatePage",
            StepAnnotations::new(
                "confluence-pages",
                "Confluence records",
                "Replace the title and body as the next Confluence page version.",
            ),
            operation,
            ConnectionRef::new("atlassian", CONNECTION_NAME),
            |input: &UpdatePageInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_update_page_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdatePageFlow {
    type StartInput = UpdatePageInput;

    fn flow_type(&self) -> &'static str {
        "RustConfluenceUpdatePage"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdatePageFlow::new(client.update_page())?)
}

#[test]
fn finds_the_saved_version_after_dex_retries_and_another_edit() -> Result<(), Box<dyn Error>> {
    use serde_json::json;
    use support::fixture::RecordedProvider;

    let mut unconfirmed = RecordedProvider::scenario("updatePage-server-error")?;
    unconfirmed["exchanges"][0]["requestBody"]["version"]["message"] =
        json!("Updated policy [dex:*");
    let mut history = RecordedProvider::scenario("updatePage-version-conflict")?;
    history["exchanges"][0]["requestBody"]["version"]["message"] = json!("Updated policy [dex:*");
    history["exchanges"][2]["returnVersionMessage"] = json!(true);
    let mut exchanges = vec![RecordedProvider::site_lookup()];
    exchanges.append(unconfirmed["exchanges"].as_array_mut().unwrap());
    exchanges.append(history["exchanges"].as_array_mut().unwrap());

    let mut updated = RecordedProvider::scenario("updatePage-success")?;
    updated["expected"]["output"]["isConfirmedByReadBack"] = json!(true);
    let fixture = RecordedProvider::from_exchanges(updated, exchanges)?;
    let client = fixture.client()?;
    let output: UpdatePageOutput = support::read_once(
        || UpdatePageFlow::new(client.update_page()),
        fixture.input(),
    )?;
    fixture.verify(output);
    Ok(())
}
