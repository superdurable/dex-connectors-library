// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_tianapi::{
    Client, GetHolidayStatusInput, GetHolidayStatusOperation, GetHolidayStatusOutput,
    new_get_holiday_status_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "tianapi";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct HolidayStatusRequest {
    #[serde(rename = "date")]
    date: String,
}

// dex:group group-id:get-holiday-status group-label:"GetHolidayStatus"
// dex:explanation text:"Complete the Flow with the selected TianAPI result."
struct CompleteGetHolidayStatus;

impl Step for CompleteGetHolidayStatus {
    type Input = QueryResult<Option<GetHolidayStatusOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:tianapi group-label:"TianAPI"
// dex:explanation text:"Map the caller's selection to the TianAPI query."
struct PrepareGetHolidayStatus {
    query: Arc<QueryStep<GetHolidayStatusInput, GetHolidayStatusOperation>>,
}
impl Step for PrepareGetHolidayStatus {
    type Input = HolidayStatusRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetHolidayStatusInput { date: request.date };
        Ok(StepDecision::go_to::<
            QueryStep<GetHolidayStatusInput, GetHolidayStatusOperation>,
        >(&self.query, filters))
    }
}

struct GetHolidayStatusFlow {
    start: PrepareGetHolidayStatus,
    query: Arc<QueryStep<GetHolidayStatusInput, GetHolidayStatusOperation>>,
    complete: CompleteGetHolidayStatus,
}

impl GetHolidayStatusFlow {
    fn new(operation: GetHolidayStatusOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetHolidayStatus;
        let config = QueryStepConfig::new(
            "GetHolidayStatus",
            StepAnnotations::new(
                "get-holiday-status",
                "GetHolidayStatus",
                "Look up one Chinese calendar date.",
            ),
            operation,
            ConnectionRef::new("tianapi", CONNECTION_NAME),
            |input: &GetHolidayStatusInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_holiday_status_step(config)?);
        Ok(Self {
            start: PrepareGetHolidayStatus {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetHolidayStatusFlow {
    type StartInput = HolidayStatusRequest;

    fn flow_type(&self) -> &'static str {
        "RustTianAPIGetHolidayStatus"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetHolidayStatusInput, GetHolidayStatusOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetHolidayStatusFlow::new(client.get_holiday_status())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getHolidayStatus")?;
    let client = fixture.client()?;
    let result: GetHolidayStatusOutput = support::read_once(
        || GetHolidayStatusFlow::new(client.get_holiday_status()),
        HolidayStatusRequest {
            date: "2021-01-01".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
