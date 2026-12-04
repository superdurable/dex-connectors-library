// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    AccountUsage, Client, GetUsageInput, GetUsageOperation, new_get_usage_step,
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

// dex:group group-id:get-usage group-label:"Get usage"
// dex:explanation text:"Return the AccountUsage result."
struct ReturnAccountUsage;

impl Step for ReturnAccountUsage {
    type Input = QueryResult<Option<AccountUsage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetUsageFlow {
    query: QueryStep<GetUsageInput, GetUsageOperation>,
    complete: ReturnAccountUsage,
}

impl GetUsageFlow {
    fn new(operation: GetUsageOperation) -> Result<Self, ValidationError> {
        let complete = ReturnAccountUsage;
        let config = QueryStepConfig::new(
            "GetUsage",
            StepAnnotations::new("get-usage", "Get usage", "Get usage from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetUsageInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_usage_step(config)?,
            complete,
        })
    }
}

impl Flow for GetUsageFlow {
    type StartInput = GetUsageInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetUsage"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetUsageFlow::new(client.get_usage())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, AccountUsage>("getUsage", |client| {
        GetUsageFlow::new(client.get_usage())
    })
}
