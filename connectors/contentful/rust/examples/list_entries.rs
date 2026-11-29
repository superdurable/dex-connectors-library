// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_contentful::{
    Client, ListEntriesInput, ListEntriesOperation, ListEntriesOutput, new_list_entries_step,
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
// dex:explanation text:"Return the listEntries result."
struct ReturnListEntriesOutput;

impl Step for ReturnListEntriesOutput {
    type Input = QueryResult<Option<ListEntriesOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListEntriesFlow {
    query: QueryStep<ListEntriesInput, ListEntriesOperation>,
    complete: ReturnListEntriesOutput,
}

impl ListEntriesFlow {
    fn new(operation: ListEntriesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnListEntriesOutput;
        let config = QueryStepConfig::new(
            "ListEntries",
            StepAnnotations::new(
                "contentful",
                "Contentful",
                "List one page of published entries.",
            ),
            operation,
            ConnectionRef::new("contentful", CONNECTION_NAME),
            |input: &ListEntriesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_entries_step(config)?,
            complete,
        })
    }
}

impl Flow for ListEntriesFlow {
    type StartInput = ListEntriesInput;

    fn flow_type(&self) -> &'static str {
        "RustContentfulListEntries"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListEntriesFlow::new(client.list_entries())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listEntries")?;
    let client = fixture.client()?;
    let result: ListEntriesOutput = support::read_once(
        || ListEntriesFlow::new(client.list_entries()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
