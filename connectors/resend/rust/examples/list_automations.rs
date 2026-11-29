// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    AutomationPage, Client, ListAutomationsInput, ListAutomationsOperation,
    new_list_automations_step,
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

// dex:group group-id:list-automations group-label:"List automations"
// dex:explanation text:"Return the AutomationPage result."
struct ReturnAutomationPage;

impl Step for ReturnAutomationPage {
    type Input = QueryResult<Option<AutomationPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListAutomationsFlow {
    query: QueryStep<ListAutomationsInput, ListAutomationsOperation>,
    complete: ReturnAutomationPage,
}

impl ListAutomationsFlow {
    fn new(operation: ListAutomationsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAutomationPage;
        let config = QueryStepConfig::new(
            "ListAutomations",
            StepAnnotations::new(
                "list-automations",
                "List automations",
                "List automations from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListAutomationsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_automations_step(config)?,
            complete,
        })
    }
}

impl Flow for ListAutomationsFlow {
    type StartInput = ListAutomationsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListAutomations"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListAutomationsFlow::new(client.list_automations())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, AutomationPage>("listAutomations", |client| {
        ListAutomationsFlow::new(client.list_automations())
    })
}
