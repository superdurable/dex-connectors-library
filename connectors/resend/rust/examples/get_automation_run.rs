// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    AutomationRun, Client, GetAutomationRunInput, GetAutomationRunOperation,
    new_get_automation_run_step,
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

// dex:group group-id:get-automation-run group-label:"Get automation run"
// dex:explanation text:"Return the AutomationRun result."
struct ReturnAutomationRun;

impl Step for ReturnAutomationRun {
    type Input = QueryResult<Option<AutomationRun>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetAutomationRunFlow {
    query: QueryStep<GetAutomationRunInput, GetAutomationRunOperation>,
    complete: ReturnAutomationRun,
}

impl GetAutomationRunFlow {
    fn new(operation: GetAutomationRunOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAutomationRun;
        let config = QueryStepConfig::new(
            "GetAutomationRun",
            StepAnnotations::new(
                "get-automation-run",
                "Get automation run",
                "Get automation run from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetAutomationRunInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_automation_run_step(config)?,
            complete,
        })
    }
}

impl Flow for GetAutomationRunFlow {
    type StartInput = GetAutomationRunInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetAutomationRun"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetAutomationRunFlow::new(client.get_automation_run())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, AutomationRun>("getAutomationRun", |client| {
        GetAutomationRunFlow::new(client.get_automation_run())
    })
}
