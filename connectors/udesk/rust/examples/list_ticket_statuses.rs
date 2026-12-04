// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_udesk::{
    Client, ListTicketStatusesInput, ListTicketStatusesOperation, ListTicketStatusesOutput,
    new_list_ticket_statuses_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "udesk";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct StatusFilter {
    #[serde(
        rename = "enabledOnly",
        default,
        skip_serializing_if = "Option::is_none"
    )]
    enabled_only: Option<bool>,
}

// dex:group group-id:udesk group-label:"Udesk"
// dex:explanation text:"Complete the Flow with the selected Udesk result."
struct CompleteListTicketStatuses;

impl Step for CompleteListTicketStatuses {
    type Input = QueryResult<Option<ListTicketStatusesOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:udesk group-label:"Udesk"
// dex:explanation text:"Pass the caller's optional enabled flag to the ticket-status query."
struct SelectStatuses {
    query: Arc<QueryStep<ListTicketStatusesInput, ListTicketStatusesOperation>>,
}
impl Step for SelectStatuses {
    type Input = StatusFilter;
    fn execute(&self, _: &mut Context, filter: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ListTicketStatusesInput, ListTicketStatusesOperation>,
        >(
            &self.query,
            ListTicketStatusesInput {
                enabled_only: filter.enabled_only,
            },
        ))
    }
}

struct ListTicketStatusesFlow {
    start: SelectStatuses,
    query: Arc<QueryStep<ListTicketStatusesInput, ListTicketStatusesOperation>>,
    complete: CompleteListTicketStatuses,
}

impl ListTicketStatusesFlow {
    fn new(operation: ListTicketStatusesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListTicketStatuses;
        let config = QueryStepConfig::new(
            "ListTicketStatuses",
            StepAnnotations::new(
                "udesk",
                "ListTicketStatuses",
                "Read the ticket status list.",
            ),
            operation,
            ConnectionRef::new("udesk", CONNECTION_NAME),
            |input: &ListTicketStatusesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_ticket_statuses_step(config)?);
        Ok(Self {
            start: SelectStatuses {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListTicketStatusesFlow {
    type StartInput = StatusFilter;

    fn flow_type(&self) -> &'static str {
        "RustUdeskListTicketStatuses"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListTicketStatusesInput, ListTicketStatusesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListTicketStatusesFlow::new(client.list_ticket_statuses())?)
}

#[test]
fn retries_and_returns_list_ticket_statuses() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new()?);
    let client = provider.client()?;
    let result: ListTicketStatusesOutput = support::read_once(
        || ListTicketStatusesFlow::new(client.list_ticket_statuses()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
