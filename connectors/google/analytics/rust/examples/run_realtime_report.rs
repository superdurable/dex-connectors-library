// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_analytics::{
    Client, ReportPage, RunRealtimeReportInput, RunRealtimeReportOperation,
    new_run_realtime_report_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "google-analytics-4";

// dex:group group-id:google-analytics-4 group-label:"Google Analytics resources"
// dex:explanation text:"Return the selected Google Analytics resources to the caller."
struct ReturnReportPage;

impl Step for ReturnReportPage {
    type Input = QueryResult<Option<ReportPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct RunRealtimeReportFlow {
    query: QueryStep<RunRealtimeReportInput, RunRealtimeReportOperation>,
    complete: ReturnReportPage,
}

impl RunRealtimeReportFlow {
    fn new(operation: RunRealtimeReportOperation) -> Result<Self, ValidationError> {
        let complete = ReturnReportPage;
        let config = QueryStepConfig::new(
            "RunRealtimeReport",
            StepAnnotations::new(
                "google-analytics-4",
                "Google Analytics resources",
                "Run the GA4 runRealtimeReport query.",
            ),
            operation,
            ConnectionRef::new("google-analytics-4", CONNECTION_NAME),
            |input: &RunRealtimeReportInput| input.clone(),
            BTreeMap::from([("reported".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_run_realtime_report_step(config)?,
            complete,
        })
    }
}

impl Flow for RunRealtimeReportFlow {
    type StartInput = RunRealtimeReportInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleAnalyticsRunRealtimeReport"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = std::sync::Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(RunRealtimeReportFlow::new(queries.run_realtime_report())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("runRealtimeReport-reported")?;
    let queries = provider.client()?;
    let result: ReportPage = support::run_flow(
        || RunRealtimeReportFlow::new(queries.run_realtime_report()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
