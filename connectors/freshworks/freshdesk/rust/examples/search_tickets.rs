// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_freshworks_freshdesk::{
    Client, SearchTicketsInput, SearchTicketsOperation, SearchTicketsOutput,
    new_search_tickets_step,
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
    type Input = QueryResult<Option<SearchTicketsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SearchTicketsFlow {
    query: QueryStep<SearchTicketsInput, SearchTicketsOperation>,
    complete: ReturnTickets,
}

impl SearchTicketsFlow {
    fn new(operation: SearchTicketsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTickets;
        let config = QueryStepConfig::new(
            "SearchTickets",
            StepAnnotations::new(
                "freshdesk-records",
                "Freshdesk records",
                "Find tickets using the selected filters and optional requester.",
            ),
            operation,
            ConnectionRef::new("freshdesk", CONNECTION_NAME),
            |input: &SearchTicketsInput| input.clone(),
            BTreeMap::from([("searched".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_search_tickets_step(config)?,
            complete,
        })
    }
}

impl Flow for SearchTicketsFlow {
    type StartInput = SearchTicketsInput;

    fn flow_type(&self) -> &'static str {
        "RustFreshdeskSearchTickets"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(SearchTicketsFlow::new(client.search_tickets())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("searchTickets-searched")?;
    let client = fixture.client()?;
    let result: SearchTicketsOutput = support::read_once(
        || SearchTicketsFlow::new(client.search_tickets()),
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
