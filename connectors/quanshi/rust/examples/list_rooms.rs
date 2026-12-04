// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_quanshi::{
    Client, ListRoomsInput, ListRoomsOperation, ListRoomsOutput, new_list_rooms_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "quanshi";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct RoomRequest {}

// dex:group group-id:quanshi group-label:"Quanshi"
// dex:explanation text:"Complete the Flow with the selected Quanshi result."
struct CompleteListRooms;

impl Step for CompleteListRooms {
    type Input = QueryResult<Option<ListRoomsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:quanshi group-label:"Quanshi"
// dex:explanation text:"Map the caller's selection to the Quanshi query."
struct PrepareListRooms {
    query: Arc<QueryStep<ListRoomsInput, ListRoomsOperation>>,
}
impl Step for PrepareListRooms {
    type Input = RoomRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListRoomsInput {};
        Ok(StepDecision::go_to::<
            QueryStep<ListRoomsInput, ListRoomsOperation>,
        >(&self.query, filters))
    }
}

struct ListRoomsFlow {
    start: PrepareListRooms,
    query: Arc<QueryStep<ListRoomsInput, ListRoomsOperation>>,
    complete: CompleteListRooms,
}

impl ListRoomsFlow {
    fn new(operation: ListRoomsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListRooms;
        let config = QueryStepConfig::new(
            "ListRooms",
            StepAnnotations::new("quanshi", "ListRooms", "Read the room list."),
            operation,
            ConnectionRef::new("quanshi", CONNECTION_NAME),
            |input: &ListRoomsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_rooms_step(config)?);
        Ok(Self {
            start: PrepareListRooms {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListRoomsFlow {
    type StartInput = RoomRequest;

    fn flow_type(&self) -> &'static str {
        "RustQuanshiListRooms"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListRoomsInput, ListRoomsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListRoomsFlow::new(client.list_rooms())?)
}

#[test]
fn retries_and_returns_list_rooms() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: ListRoomsOutput = support::read_once(
        || ListRoomsFlow::new(client.list_rooms()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 4);
    Ok(())
}
