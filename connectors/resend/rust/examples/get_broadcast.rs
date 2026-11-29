// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Broadcast, Client, GetBroadcastInput, GetBroadcastOperation, new_get_broadcast_step,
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

// dex:group group-id:get-broadcast group-label:"Read broadcast"
// dex:explanation text:"Return the Broadcast result."
struct ReturnBroadcast;

impl Step for ReturnBroadcast {
    type Input = QueryResult<Option<Broadcast>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetBroadcastFlow {
    query: QueryStep<GetBroadcastInput, GetBroadcastOperation>,
    complete: ReturnBroadcast,
}

impl GetBroadcastFlow {
    fn new(operation: GetBroadcastOperation) -> Result<Self, ValidationError> {
        let complete = ReturnBroadcast;
        let config = QueryStepConfig::new(
            "GetBroadcast",
            StepAnnotations::new(
                "get-broadcast",
                "Read broadcast",
                "Read one broadcast from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetBroadcastInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_broadcast_step(config)?,
            complete,
        })
    }
}

impl Flow for GetBroadcastFlow {
    type StartInput = GetBroadcastInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetBroadcast"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetBroadcastFlow::new(client.get_broadcast())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, Broadcast>("getBroadcast", |client| {
        GetBroadcastFlow::new(client.get_broadcast())
    })
}
