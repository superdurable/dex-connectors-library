// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ListLogsInput, ListLogsOperation, RequestLogPage, new_list_logs_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:list-logs group-label:"List logs"
// dex:explanation text:"Return the RequestLogPage result."
struct ReturnRequestLogPage;

impl Step for ReturnRequestLogPage {
    type Input = QueryResult<Option<RequestLogPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListLogsFlow {
    query: QueryStep<ListLogsInput, ListLogsOperation>,
    complete: ReturnRequestLogPage,
}

impl ListLogsFlow {
    fn new(operation: ListLogsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRequestLogPage;
        let config = QueryStepConfig::new(
            "ListLogs",
            StepAnnotations::new("list-logs", "List logs", "List logs from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListLogsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_logs_step(config)?,
            complete,
        })
    }
}

impl Flow for ListLogsFlow {
    type StartInput = ListLogsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListLogs"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListLogsFlow::new(client.list_logs())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, RequestLogPage>("listLogs", |client| {
        ListLogsFlow::new(client.list_logs())
    })
}
