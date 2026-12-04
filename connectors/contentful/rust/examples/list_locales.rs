// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_contentful::{
    Client, ContentfulPageInput, ContentfulReadOutput, ListLocalesOperation, new_list_locales_step,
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
// dex:explanation text:"Return the listLocales result."
struct ReturnContentfulReadOutput;

impl Step for ReturnContentfulReadOutput {
    type Input = QueryResult<Option<ContentfulReadOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListLocalesFlow {
    query: QueryStep<ContentfulPageInput, ListLocalesOperation>,
    complete: ReturnContentfulReadOutput,
}

impl ListLocalesFlow {
    fn new(operation: ListLocalesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContentfulReadOutput;
        let config = QueryStepConfig::new(
            "ListLocales",
            StepAnnotations::new(
                "contentful",
                "Contentful",
                "List one page of environment locales.",
            ),
            operation,
            ConnectionRef::new("contentful", CONNECTION_NAME),
            |input: &ContentfulPageInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_locales_step(config)?,
            complete,
        })
    }
}

impl Flow for ListLocalesFlow {
    type StartInput = ContentfulPageInput;

    fn flow_type(&self) -> &'static str {
        "RustContentfulListLocales"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListLocalesFlow::new(client.list_locales())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listLocales")?;
    let client = fixture.client()?;
    let result: ContentfulReadOutput = support::read_once(
        || ListLocalesFlow::new(client.list_locales()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
