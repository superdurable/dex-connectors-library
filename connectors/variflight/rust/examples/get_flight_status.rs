// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_variflight::{
    Client, GetFlightStatusInput, GetFlightStatusOperation, GetFlightStatusOutput,
    new_get_flight_status_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "variflight";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct FlightStatusRequest {
    flight_number: String,
    departure_date: String,
}

// dex:group group-id:get-flight-status group-label:"GetFlightStatus"
// dex:explanation text:"Complete the Flow with the selected VariFlight result."
struct CompleteGetFlightStatus;

impl Step for CompleteGetFlightStatus {
    type Input = QueryResult<Option<GetFlightStatusOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:variflight group-label:"VariFlight"
// dex:explanation text:"Map the caller's selection to the VariFlight query."
struct PrepareGetFlightStatus {
    query: Arc<QueryStep<GetFlightStatusInput, GetFlightStatusOperation>>,
}
impl Step for PrepareGetFlightStatus {
    type Input = FlightStatusRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetFlightStatusInput {
            flight_number: request.flight_number,
            departure_date: request.departure_date,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetFlightStatusInput, GetFlightStatusOperation>,
        >(&self.query, filters))
    }
}

struct GetFlightStatusFlow {
    start: PrepareGetFlightStatus,
    query: Arc<QueryStep<GetFlightStatusInput, GetFlightStatusOperation>>,
    complete: CompleteGetFlightStatus,
}

impl GetFlightStatusFlow {
    fn new(operation: GetFlightStatusOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetFlightStatus;
        let config = QueryStepConfig::new(
            "GetFlightStatus",
            StepAnnotations::new(
                "get-flight-status",
                "GetFlightStatus",
                "Read flight status for a local departure date.",
            ),
            operation,
            ConnectionRef::new("variflight", CONNECTION_NAME),
            |input: &GetFlightStatusInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_flight_status_step(config)?);
        Ok(Self {
            start: PrepareGetFlightStatus {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetFlightStatusFlow {
    type StartInput = FlightStatusRequest;

    fn flow_type(&self) -> &'static str {
        "RustVariFlightGetFlightStatus"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetFlightStatusInput, GetFlightStatusOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetFlightStatusFlow::new(client.get_flight_status())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new());
    let client = fixture.client()?;
    let result: GetFlightStatusOutput = support::read_once(
        || GetFlightStatusFlow::new(client.get_flight_status()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
