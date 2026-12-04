// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_contentful::{
    Client, ContentfulReadOutput, GetContentTypeInput, GetContentTypeOperation,
    new_get_content_type_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "contentful";

// dex:group group-id:contentful group-label:"Contentful"
// dex:explanation text:"Return the getContentType result."
struct ReturnContentfulReadOutput;

impl Step for ReturnContentfulReadOutput {
    type Input = QueryResult<Option<ContentfulReadOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetContentTypeFlow {
    query: QueryStep<GetContentTypeInput, GetContentTypeOperation>,
    complete: ReturnContentfulReadOutput,
}

impl GetContentTypeFlow {
    fn new(operation: GetContentTypeOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContentfulReadOutput;
        let config = QueryStepConfig::new(
            "GetContentType",
            StepAnnotations::new("contentful", "Contentful", "Read a published content type."),
            operation,
            ConnectionRef::new("contentful", CONNECTION_NAME),
            |input: &GetContentTypeInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_content_type_step(config)?,
            complete,
        })
    }
}

impl Flow for GetContentTypeFlow {
    type StartInput = GetContentTypeInput;

    fn flow_type(&self) -> &'static str {
        "RustContentfulGetContentType"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetContentTypeFlow::new(client.get_content_type())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getContentType")?;
    let client = fixture.client()?;
    let result: ContentfulReadOutput = support::read_once(
        || GetContentTypeFlow::new(client.get_content_type()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
