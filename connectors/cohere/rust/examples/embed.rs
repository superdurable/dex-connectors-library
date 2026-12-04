// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_cohere::{Client, EmbedInput, EmbedOperation, EmbedOutput, new_embed_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "cohere";

// dex:group group-id:cohere group-label:"Cohere"
// dex:explanation text:"Return the embed result."
struct ReturnEmbedOutput;

impl Step for ReturnEmbedOutput {
    type Input = QueryResult<Option<EmbedOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct EmbedFlow {
    query: QueryStep<EmbedInput, EmbedOperation>,
    complete: ReturnEmbedOutput,
}

impl EmbedFlow {
    fn new(operation: EmbedOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEmbedOutput;
        let config = QueryStepConfig::new(
            "Embed",
            StepAnnotations::new(
                "cohere",
                "Cohere",
                "Embed the input texts as ordered vectors.",
            ),
            operation,
            ConnectionRef::new("cohere", CONNECTION_NAME),
            |input: &EmbedInput| input.clone(),
            BTreeMap::from([("embedded".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_embed_step(config)?,
            complete,
        })
    }
}

impl Flow for EmbedFlow {
    type StartInput = EmbedInput;

    fn flow_type(&self) -> &'static str {
        "RustCohereEmbed"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(EmbedFlow::new(client.embed())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("embed")?;
    let client = fixture.client()?;
    let result: EmbedOutput = support::read_once(
        || EmbedFlow::new(client.embed()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
