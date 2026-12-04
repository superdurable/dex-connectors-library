// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_jdlogistics::{
    Client, QueryWaybillTraceInput, QueryWaybillTraceOperation, WaybillTrace,
    new_query_waybill_trace_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "jdlogistics";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct WaybillRequest {
    #[serde(rename = "waybillNo")]
    waybill_no: String,
}

// dex:group group-id:waybill-trace group-label:"QueryWaybillTrace"
// dex:explanation text:"Complete the Flow with the selected JDLogistics result."
struct CompleteQueryWaybillTrace;

impl Step for CompleteQueryWaybillTrace {
    type Input = QueryResult<Option<WaybillTrace>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:jdlogistics group-label:"JDLogistics"
// dex:explanation text:"Map the caller's selection to the JDLogistics query."
struct PrepareQueryWaybillTrace {
    query: Arc<QueryStep<QueryWaybillTraceInput, QueryWaybillTraceOperation>>,
}
impl Step for PrepareQueryWaybillTrace {
    type Input = WaybillRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let input = QueryWaybillTraceInput {
            waybill_no: request.waybill_no,
        };
        Ok(StepDecision::go_to::<
            QueryStep<QueryWaybillTraceInput, QueryWaybillTraceOperation>,
        >(&self.query, input))
    }
}

struct QueryWaybillTraceFlow {
    start: PrepareQueryWaybillTrace,
    query: Arc<QueryStep<QueryWaybillTraceInput, QueryWaybillTraceOperation>>,
    complete: CompleteQueryWaybillTrace,
}

impl QueryWaybillTraceFlow {
    fn new(operation: QueryWaybillTraceOperation) -> Result<Self, ValidationError> {
        let complete = CompleteQueryWaybillTrace;
        let config = QueryStepConfig::new(
            "QueryWaybillTrace",
            StepAnnotations::new(
                "waybill-trace",
                "QueryWaybillTrace",
                "Read tracking events for the requested waybill.",
            ),
            operation,
            ConnectionRef::new("jdlogistics", CONNECTION_NAME),
            |input: &QueryWaybillTraceInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_query_waybill_trace_step(config)?);
        Ok(Self {
            start: PrepareQueryWaybillTrace {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for QueryWaybillTraceFlow {
    type StartInput = WaybillRequest;

    fn flow_type(&self) -> &'static str {
        "RustJDLogisticsQueryWaybillTrace"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<QueryWaybillTraceInput, QueryWaybillTraceOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QueryWaybillTraceFlow::new(client.query_waybill_trace())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let scenario = support::fixture::found();
    let fixture = support::fixture::TrackingApi::start(&scenario)?;
    let client = fixture.client()?;
    let trace: WaybillTrace = support::read_once(
        || QueryWaybillTraceFlow::new(client.query_waybill_trace()),
        serde_json::from_value(scenario["input"].clone())?,
    )?;
    assert_eq!(serde_json::to_value(trace)?, scenario["expected"]["output"]);
    fixture.verify();
    Ok(())
}
