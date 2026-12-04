// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_mailgun::{
    Client, EventsOutput, GetEventsInput, GetEventsOperation, new_get_events_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "mailgun";

// dex:group group-id:mailgun group-label:"Mailgun"
// dex:explanation text:"Return the Mailgun operation result."
struct ReturnRecord;

impl Step for ReturnRecord {
    type Input = QueryResult<Option<EventsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetEventsFlow {
    query: QueryStep<GetEventsInput, GetEventsOperation>,
    complete: ReturnRecord,
}

impl GetEventsFlow {
    fn new(operation: GetEventsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRecord;
        let config = QueryStepConfig::new(
            "GetEvents",
            StepAnnotations::new(
                "mailgun",
                "Mailgun",
                "Read one sending domain’s delivery events.",
            ),
            operation,
            ConnectionRef::new("mailgun", CONNECTION_NAME),
            |input: &GetEventsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_events_step(config)?,
            complete,
        })
    }
}

impl Flow for GetEventsFlow {
    type StartInput = GetEventsInput;

    fn flow_type(&self) -> &'static str {
        "RustMailgunGetEvents"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetEventsFlow::new(client.get_events())?)
}

#[test]
fn retries_and_returns_get_events() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::MailgunApi::start("getEvents-retry-recovery")?;
    let client = provider.client()?;
    let result: EventsOutput = support::read_once(
        || GetEventsFlow::new(client.get_events()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
