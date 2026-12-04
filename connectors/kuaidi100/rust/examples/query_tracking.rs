// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_kuaidi100::{
    Client, QueryTrackingInput, QueryTrackingOperation, QueryTrackingOutput,
    new_query_tracking_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "kuaidi100";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct WaybillRequest {
    #[serde(rename = "carrierCode")]
    carrier_code: String,
    #[serde(rename = "trackingNumber")]
    tracking_number: String,
    #[serde(default, rename = "phone")]
    phone: String,
}

// dex:group group-id:parcel-tracking group-label:"QueryTracking"
// dex:explanation text:"Complete the Flow with the selected Kuaidi100 result."
struct CompleteQueryTracking;

impl Step for CompleteQueryTracking {
    type Input = QueryResult<Option<QueryTrackingOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:kuaidi100 group-label:"Kuaidi100"
// dex:explanation text:"Map the caller's selection to the Kuaidi100 query."
struct PrepareQueryTracking {
    query: Arc<QueryStep<QueryTrackingInput, QueryTrackingOperation>>,
}
impl Step for PrepareQueryTracking {
    type Input = WaybillRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let input = QueryTrackingInput {
            carrier_code: request.carrier_code,
            tracking_number: request.tracking_number,
            phone: request.phone,
        };
        Ok(StepDecision::go_to::<
            QueryStep<QueryTrackingInput, QueryTrackingOperation>,
        >(&self.query, input))
    }
}

struct QueryTrackingFlow {
    start: PrepareQueryTracking,
    query: Arc<QueryStep<QueryTrackingInput, QueryTrackingOperation>>,
    complete: CompleteQueryTracking,
}

impl QueryTrackingFlow {
    fn new(operation: QueryTrackingOperation) -> Result<Self, ValidationError> {
        let complete = CompleteQueryTracking;
        let config = QueryStepConfig::new(
            "QueryTracking",
            StepAnnotations::new(
                "parcel-tracking",
                "QueryTracking",
                "Read tracking events for the requested waybill.",
            ),
            operation,
            ConnectionRef::new("kuaidi100", CONNECTION_NAME),
            |input: &QueryTrackingInput| input.clone(),
            BTreeMap::from([("retrieved".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_query_tracking_step(config)?);
        Ok(Self {
            start: PrepareQueryTracking {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for QueryTrackingFlow {
    type StartInput = WaybillRequest;

    fn flow_type(&self) -> &'static str {
        "RustKuaidi100QueryTracking"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<QueryTrackingInput, QueryTrackingOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QueryTrackingFlow::new(client.query_tracking())?)
}
#[test]
fn retrieves_tracking_history_in_dex() -> Result<(), Box<dyn Error>> {
    for name in ["queryTracking-retrieved", "queryTracking-withoutPhone"] {
        let scenario = support::fixture::scenario_named(name);
        let fixture = support::fixture::TrackingApi::start(&scenario)?;
        let client = fixture.client()?;
        let trace: QueryTrackingOutput = support::read_once(
            || QueryTrackingFlow::new(client.query_tracking()),
            serde_json::from_value(scenario["input"].clone())?,
        )?;
        assert_eq!(serde_json::to_value(trace)?, scenario["expected"]["output"]);
        fixture.verify();
    }
    Ok(())
}
