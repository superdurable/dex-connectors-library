// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Automation, Client, GetAutomationInput, GetAutomationOperation, new_get_automation_step,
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

// dex:group group-id:get-automation group-label:"Get automation"
// dex:explanation text:"Return the Automation result."
struct ReturnAutomation;

impl Step for ReturnAutomation {
    type Input = QueryResult<Option<Automation>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetAutomationFlow {
    query: QueryStep<GetAutomationInput, GetAutomationOperation>,
    complete: ReturnAutomation,
}

impl GetAutomationFlow {
    fn new(operation: GetAutomationOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAutomation;
        let config = QueryStepConfig::new(
            "GetAutomation",
            StepAnnotations::new(
                "get-automation",
                "Get automation",
                "Get automation from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetAutomationInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_automation_step(config)?,
            complete,
        })
    }
}

impl Flow for GetAutomationFlow {
    type StartInput = GetAutomationInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetAutomation"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetAutomationFlow::new(client.get_automation())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, Automation>("getAutomation", |client| {
        GetAutomationFlow::new(client.get_automation())
    })
}
