// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_freshworks_freshdesk::{
    Client, UpdateTicketInput, UpdateTicketOperation, UpdateTicketOutput, new_update_ticket_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "freshdesk";

// dex:group group-id:freshdesk-records group-label:"Freshdesk records"
// dex:explanation text:"Return the ticket data provided by the Freshdesk query."
struct ReturnTickets;

impl Step for ReturnTickets {
    type Input = MutationResult<Option<UpdateTicketOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateTicketFlow {
    write: MutationStep<UpdateTicketInput, UpdateTicketOperation>,
    complete: ReturnTickets,
}

impl UpdateTicketFlow {
    fn new(operation: UpdateTicketOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTickets;
        let config = MutationStepConfig::new(
            "UpdateTicket",
            StepAnnotations::new(
                "freshdesk-records",
                "Freshdesk records",
                "Reconcile a Freshdesk ticket with the requested field and tag changes.",
            ),
            operation,
            ConnectionRef::new("freshdesk", CONNECTION_NAME),
            |input: &UpdateTicketInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_update_ticket_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateTicketFlow {
    type StartInput = UpdateTicketInput;

    fn flow_type(&self) -> &'static str {
        "RustFreshdeskUpdateTicket"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateTicketFlow::new(client.update_ticket())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("updateTicket-updated")?;
    let client = fixture.client()?;
    let result: UpdateTicketOutput = support::read_once(
        || UpdateTicketFlow::new(client.update_ticket()),
        fixture.input(),
    )?;
    fixture.verify(result);

    use serde_json::{Value, json};
    use support::fixture::RecordedProvider;
    let missing_answer = RecordedProvider::scenario("updateTicket-write-unknown-retries")?;
    let applied = RecordedProvider::scenario("updateTicket-already-applied")?;
    let mut replies = missing_answer["exchanges"].as_array().unwrap().clone();
    let mut ticket: Value = serde_json::from_str(replies[0]["body"].as_str().unwrap())?;
    ticket["status"] = json!(3);
    replies[0]["body"] = json!(ticket.to_string());
    replies[1]["requestBody"]["status"] = json!(2);
    replies.push(applied["exchanges"][0].clone());
    let fixture = RecordedProvider::from_exchanges(applied, replies)?;
    let client = fixture.client()?;
    let result: UpdateTicketOutput = support::read_once(
        || UpdateTicketFlow::new(client.update_ticket()),
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
