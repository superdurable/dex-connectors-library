// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_freshworks_freshdesk::{
    Client, GetTicketInput, GetTicketOperation, TicketDetails, new_get_ticket_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "freshdesk";

// dex:group group-id:freshdesk-records group-label:"Freshdesk records"
// dex:explanation text:"Return the ticket data provided by the Freshdesk query."
struct ReturnTickets;

impl Step for ReturnTickets {
    type Input = QueryResult<Option<TicketDetails>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetTicketFlow {
    query: QueryStep<GetTicketInput, GetTicketOperation>,
    complete: ReturnTickets,
}

impl GetTicketFlow {
    fn new(operation: GetTicketOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTickets;
        let config = QueryStepConfig::new(
            "GetTicket",
            StepAnnotations::new(
                "freshdesk-records",
                "Freshdesk records",
                "Read one Freshdesk ticket with its requester and first conversations.",
            ),
            operation,
            ConnectionRef::new("freshdesk", CONNECTION_NAME),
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
        "RustFreshdeskGetTicket"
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
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("getTicket-found")?;
    let client = fixture.client()?;
    let result: TicketDetails =
        support::read_once(|| GetTicketFlow::new(client.get_ticket()), fixture.input())?;
    fixture.verify(result);
    Ok(())
}
