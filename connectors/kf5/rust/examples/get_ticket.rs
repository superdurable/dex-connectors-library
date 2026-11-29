// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_kf5::{
    Client, GetTicketInput, GetTicketOperation, GetTicketOutput, new_get_ticket_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "kf5";

// dex:group group-id:tickets group-label:"Tickets"
// dex:explanation text:"Return the ticket metadata."
struct ReturnTicket;

impl Step for ReturnTicket {
    type Input = QueryResult<Option<GetTicketOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetTicketFlow {
    query: QueryStep<GetTicketInput, GetTicketOperation>,
    complete: ReturnTicket,
}

impl GetTicketFlow {
    fn new(operation: GetTicketOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTicket;
        let config = QueryStepConfig::new(
            "GetTicket",
            StepAnnotations::new("tickets", "Tickets", "Read the ticket metadata."),
            operation,
            ConnectionRef::new("kf5", CONNECTION_NAME),
            |input: &GetTicketInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_ticket_step(config)?,
            complete,
        })
    }
}

impl Flow for GetTicketFlow {
    type StartInput = GetTicketInput;

    fn flow_type(&self) -> &'static str {
        "RustKF5GetTicket"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetTicketFlow::new(client.get_ticket())?)
}

#[test]
fn retries_and_returns_only_metadata() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: GetTicketOutput = support::read_once(
        || GetTicketFlow::new(client.get_ticket()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
