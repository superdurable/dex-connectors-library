// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pinterest::{Client, GetPinInput, GetPinOperation, Pin, new_get_pin_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "pinterest";

// dex:group group-id:pinterest group-label:"Pinterest"
// dex:explanation text:"Return the selected Pinterest resource or page."
struct ReturnResource;

impl Step for ReturnResource {
    type Input = QueryResult<Option<Pin>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetPinFlow {
    query: QueryStep<GetPinInput, GetPinOperation>,
    complete: ReturnResource,
}

impl GetPinFlow {
    fn new(operation: GetPinOperation) -> Result<Self, ValidationError> {
        let complete = ReturnResource;
        // dex:group group-id:pinterest group-label:"Pinterest"
        // dex:explanation text:"Read the requested Pinterest resource or page."
        let query = new_get_pin_step(QueryStepConfig::new(
            "GetPin",
            StepAnnotations::new("pinterest", "Pinterest", "Run the Pinterest getPin query."),
            operation,
            ConnectionRef::new("pinterest", CONNECTION_NAME),
            |input: &GetPinInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        ))?;
        Ok(Self { query, complete })
    }
}

impl Flow for GetPinFlow {
    type StartInput = GetPinInput;

    fn flow_type(&self) -> &'static str {
        "RustPinterestGetPin"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetPinFlow::new(client.get_pin())?)
}
#[test]
fn verify_pinterest_query_in_dex() {
    support::fixture::verify("getPin-found", |client, input| {
        let result: Pin = support::read_once(
            || GetPinFlow::new(client.get_pin()),
            serde_json::from_value(input.clone()).unwrap(),
        )
        .unwrap();
        serde_json::to_value(result).unwrap()
    });
}
