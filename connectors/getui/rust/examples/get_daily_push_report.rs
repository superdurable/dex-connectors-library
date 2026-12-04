// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_getui::{
    Client, GetDailyPushReportInput, GetDailyPushReportOperation, GetDailyPushReportOutput,
    new_get_daily_push_report_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "getui";

// dex:group group-id:report group-label:"Report"
// dex:explanation text:"Return the daily push report."
struct ReturnDailyTotals;

impl Step for ReturnDailyTotals {
    type Input = QueryResult<Option<GetDailyPushReportOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetDailyPushReportFlow {
    query: QueryStep<GetDailyPushReportInput, GetDailyPushReportOperation>,
    complete: ReturnDailyTotals,
}

impl GetDailyPushReportFlow {
    fn new(operation: GetDailyPushReportOperation) -> Result<Self, ValidationError> {
        let complete = ReturnDailyTotals;
        let config = QueryStepConfig::new(
            "GetDailyPushReport",
            StepAnnotations::new("report", "Report", "Read the daily push report."),
            operation,
            ConnectionRef::new("getui", CONNECTION_NAME),
            |input: &GetDailyPushReportInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_daily_push_report_step(config)?,
            complete,
        })
    }
}

impl Flow for GetDailyPushReportFlow {
    type StartInput = GetDailyPushReportInput;

    fn flow_type(&self) -> &'static str {
        "RustGetuiGetDailyPushReport"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetDailyPushReportFlow::new(client.get_daily_push_report())?)
}

#[test]
fn retries_report_with_cached_token() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: GetDailyPushReportOutput = support::read_once(
        || GetDailyPushReportFlow::new(client.get_daily_push_report()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 3);
    Ok(())
}
