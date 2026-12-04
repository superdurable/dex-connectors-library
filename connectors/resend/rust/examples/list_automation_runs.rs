// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    AutomationRunPage, Client, ListAutomationRunsInput, ListAutomationRunsOperation,
    new_list_automation_runs_step,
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

// dex:group group-id:list-automation-runs group-label:"List automation runs"
// dex:explanation text:"Return the AutomationRunPage result."
struct ReturnAutomationRunPage;

impl Step for ReturnAutomationRunPage {
    type Input = QueryResult<Option<AutomationRunPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListAutomationRunsFlow {
    query: QueryStep<ListAutomationRunsInput, ListAutomationRunsOperation>,
    complete: ReturnAutomationRunPage,
}

impl ListAutomationRunsFlow {
    fn new(operation: ListAutomationRunsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAutomationRunPage;
        let config = QueryStepConfig::new(
            "ListAutomationRuns",
            StepAnnotations::new(
                "list-automation-runs",
                "List automation runs",
                "List automation runs from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListAutomationRunsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_automation_runs_step(config)?,
            complete,
        })
    }
}

impl Flow for ListAutomationRunsFlow {
    type StartInput = ListAutomationRunsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListAutomationRuns"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListAutomationRunsFlow::new(client.list_automation_runs())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, AutomationRunPage>("listAutomationRuns", |client| {
        ListAutomationRunsFlow::new(client.list_automation_runs())
    })
}
