// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, GetSuppressionInput, GetSuppressionOperation, Suppression, new_get_suppression_step,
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

// dex:group group-id:get-suppression group-label:"Get suppression"
// dex:explanation text:"Return the Suppression result."
struct ReturnSuppression;

impl Step for ReturnSuppression {
    type Input = QueryResult<Option<Suppression>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetSuppressionFlow {
    query: QueryStep<GetSuppressionInput, GetSuppressionOperation>,
    complete: ReturnSuppression,
}

impl GetSuppressionFlow {
    fn new(operation: GetSuppressionOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSuppression;
        let config = QueryStepConfig::new(
            "GetSuppression",
            StepAnnotations::new(
                "get-suppression",
                "Get suppression",
                "Get suppression from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetSuppressionInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_suppression_step(config)?,
            complete,
        })
    }
}

impl Flow for GetSuppressionFlow {
    type StartInput = GetSuppressionInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetSuppression"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetSuppressionFlow::new(client.get_suppression())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, Suppression>("getSuppression", |client| {
        GetSuppressionFlow::new(client.get_suppression())
    })
}
