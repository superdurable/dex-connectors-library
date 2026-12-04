// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_polyv::{
    Client, ListChannelsInput, ListChannelsOperation, ListChannelsOutput, new_list_channels_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "polyv";

// dex:group group-id:polyv group-label:"Polyv"
// dex:explanation text:"Return the listChannels result."
struct ReturnListChannelsOutput;

impl Step for ReturnListChannelsOutput {
    type Input = QueryResult<Option<ListChannelsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListChannelsFlow {
    query: QueryStep<ListChannelsInput, ListChannelsOperation>,
    complete: ReturnListChannelsOutput,
}

impl ListChannelsFlow {
    fn new(operation: ListChannelsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnListChannelsOutput;
        let config = QueryStepConfig::new(
            "ListChannels",
            StepAnnotations::new(
                "polyv",
                "Polyv",
                "List live channel IDs available to the account.",
            ),
            operation,
            ConnectionRef::new("polyv", CONNECTION_NAME),
            |input: &ListChannelsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_channels_step(config)?,
            complete,
        })
    }
}

impl Flow for ListChannelsFlow {
    type StartInput = ListChannelsInput;

    fn flow_type(&self) -> &'static str {
        "RustPolyvListChannels"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListChannelsFlow::new(client.list_channels())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listChannels")?;
    let client = fixture.client()?;
    let result: ListChannelsOutput = support::read_once(
        || ListChannelsFlow::new(client.list_channels()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
