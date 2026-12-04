// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_freshworks_freshdesk::{
    Client, CreateTicketInput, CreateTicketOperation, CreateTicketOutput, new_create_ticket_step,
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
    type Input = MutationResult<Option<CreateTicketOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct CreateTicketFlow {
    write: MutationStep<CreateTicketInput, CreateTicketOperation>,
    complete: ReturnTickets,
}

impl CreateTicketFlow {
    fn new(operation: CreateTicketOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTickets;
        let config = MutationStepConfig::new(
            "CreateTicket",
            StepAnnotations::new(
                "freshdesk-records",
                "Freshdesk records",
                "Create one ticket with the supplied requester, fields, and description.",
            ),
            operation,
            ConnectionRef::new("freshdesk", CONNECTION_NAME),
            |input: &CreateTicketInput| input.clone(),
            BTreeMap::from([("created".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            write: new_create_ticket_step(config)?,
            complete,
        })
    }
}

impl Flow for CreateTicketFlow {
    type StartInput = CreateTicketInput;

    fn flow_type(&self) -> &'static str {
        "RustFreshdeskCreateTicket"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(CreateTicketFlow::new(client.create_ticket())?)
}

#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProvider::new("createTicket-created")?;
    let client = fixture.client()?;
    let result: CreateTicketOutput = support::read_once(
        || CreateTicketFlow::new(client.create_ticket()),
        fixture.input(),
    )?;
    fixture.verify(result);

    use serde_json::json;
    use support::fixture::RecordedProvider;
    let scenario = RecordedProvider::scenario("createTicket-accepted-id-read-back")?;
    let mut replies = scenario["exchanges"].as_array().unwrap().clone();
    let mut unavailable = replies[1].clone();
    unavailable["status"] = json!(503);
    unavailable["body"] = json!("{}");
    replies.insert(1, unavailable);
    let fixture = RecordedProvider::from_exchanges(scenario, replies)?;
    let client = fixture.client()?;
    let result: CreateTicketOutput = support::read_once(
        || CreateTicketFlow::new(client.create_ticket()),
        fixture.input(),
    )?;
    fixture.verify(result);
    Ok(())
}
