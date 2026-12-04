// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_mixpanel::{
    Client, ExportEventsInput, ExportEventsOperation, ExportedEvents, new_export_events_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "mixpanel";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct Request {
    /// FromDate is the inclusive YYYY-MM-DD start date.
    #[serde(rename = "fromDate")]
    from_date: String,
    /// ToDate is the inclusive YYYY-MM-DD end date.
    #[serde(rename = "toDate")]
    to_date: String,
    /// Limit is the maximum number of raw events, from 1 through 100.
    #[serde(rename = "limit")]
    limit: i64,
}

// dex:group group-id:mixpanel group-label:"Mixpanel"
// dex:explanation text:"Complete the Flow with the selected Mixpanel result."
struct CompleteExportEvents;

impl Step for CompleteExportEvents {
    type Input = QueryResult<Option<ExportedEvents>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:mixpanel group-label:"Mixpanel"
// dex:explanation text:"Export bounded event identities."
struct PrepareRequest {
    query: Arc<QueryStep<ExportEventsInput, ExportEventsOperation>>,
}
impl Step for PrepareRequest {
    type Input = Request;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ExportEventsInput, ExportEventsOperation>,
        >(
            &self.query,
            ExportEventsInput {
                from_date: request.from_date,
                to_date: request.to_date,
                limit: request.limit,
            },
        ))
    }
}

struct ExportEventsFlow {
    start: PrepareRequest,
    query: Arc<QueryStep<ExportEventsInput, ExportEventsOperation>>,
    complete: CompleteExportEvents,
}

impl ExportEventsFlow {
    fn new(operation: ExportEventsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteExportEvents;
        let config = QueryStepConfig::new(
            "ExportEvents",
            StepAnnotations::new(
                "mixpanel",
                "ExportEvents",
                "Export bounded event identities.",
            ),
            operation,
            ConnectionRef::new("mixpanel", CONNECTION_NAME),
            |input: &ExportEventsInput| input.clone(),
            BTreeMap::from([("exported".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_export_events_step(config)?);
        Ok(Self {
            start: PrepareRequest {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ExportEventsFlow {
    type StartInput = Request;

    fn flow_type(&self) -> &'static str {
        "RustMixpanelExportEvents"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ExportEventsInput, ExportEventsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ExportEventsFlow::new(client.export_events())?)
}

#[test]
fn retries_and_returns_export_events() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new("exportEvents")?);
    let client = provider.client()?;
    let result: ExportedEvents = support::read_once(
        || ExportEventsFlow::new(client.export_events()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
