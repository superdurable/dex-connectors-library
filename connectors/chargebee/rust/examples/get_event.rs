// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_chargebee::{
    Client, EventSummary, GetEventInput, GetEventOperation, new_get_event_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "chargebee";

// dex:group group-id:chargebee group-label:"Chargebee"
// dex:explanation text:"Return the getEvent result."
struct ReturnEventSummary;

impl Step for ReturnEventSummary {
    type Input = QueryResult<Option<EventSummary>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetEventFlow {
    query: QueryStep<GetEventInput, GetEventOperation>,
    complete: ReturnEventSummary,
}

impl GetEventFlow {
    fn new(operation: GetEventOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEventSummary;
        let config = QueryStepConfig::new(
            "GetEvent",
            StepAnnotations::new(
                "chargebee",
                "Chargebee",
                "Read one event by its Chargebee ID.",
            ),
            operation,
            ConnectionRef::new("chargebee", CONNECTION_NAME),
            |input: &GetEventInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_event_step(config)?,
            complete,
        })
    }
}

impl Flow for GetEventFlow {
    type StartInput = GetEventInput;

    fn flow_type(&self) -> &'static str {
        "RustChargebeeGetEvent"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetEventFlow::new(client.get_event())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getEvent")?;
    let client = fixture.client()?;
    let result: EventSummary = support::read_once(
        || GetEventFlow::new(client.get_event()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
