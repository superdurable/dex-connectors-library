// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_zego::{
    Client, GetRoomUserCountInput, GetRoomUserCountOperation, GetRoomUserCountOutput,
    new_get_room_user_count_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "zego";

// dex:group group-id:room group-label:"Room"
// dex:explanation text:"Return the room member count."
struct ReturnRoomCount;

impl Step for ReturnRoomCount {
    type Input = QueryResult<Option<GetRoomUserCountOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetRoomUserCountFlow {
    query: QueryStep<GetRoomUserCountInput, GetRoomUserCountOperation>,
    complete: ReturnRoomCount,
}

impl GetRoomUserCountFlow {
    fn new(operation: GetRoomUserCountOperation) -> Result<Self, ValidationError> {
        let complete = ReturnRoomCount;
        let config = QueryStepConfig::new(
            "GetRoomUserCount",
            StepAnnotations::new("room", "Room", "Read the room member count."),
            operation,
            ConnectionRef::new("zego", CONNECTION_NAME),
            |input: &GetRoomUserCountInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_room_user_count_step(config)?,
            complete,
        })
    }
}

impl Flow for GetRoomUserCountFlow {
    type StartInput = GetRoomUserCountInput;

    fn flow_type(&self) -> &'static str {
        "RustZegoGetRoomUserCount"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetRoomUserCountFlow::new(client.get_room_user_count())?)
}

#[test]
fn retries_and_returns_room_count() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: GetRoomUserCountOutput = support::read_once(
        || GetRoomUserCountFlow::new(client.get_room_user_count()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
