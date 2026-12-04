// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_search_console::{
    Client, InspectURLInput, InspectURLOperation, URLInspectionResult, new_inspect_url_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "google-search-console";

// dex:group group-id:google-search-console group-label:"Google Search Console resources"
// dex:explanation text:"Return the selected Google Search Console resources to the caller."
struct ReturnURLInspectionResult;

impl Step for ReturnURLInspectionResult {
    type Input = QueryResult<Option<URLInspectionResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct InspectURLFlow {
    query: QueryStep<InspectURLInput, InspectURLOperation>,
    complete: ReturnURLInspectionResult,
}

impl InspectURLFlow {
    fn new(operation: InspectURLOperation) -> Result<Self, ValidationError> {
        let complete = ReturnURLInspectionResult;
        // dex:group group-id:google-search-console group-label:"Google Search Console"
        // dex:explanation text:"Read the selected Search Console resource through its OAuth connection."
        let query = new_inspect_url_step(QueryStepConfig::new(
            "InspectURL",
            StepAnnotations::new(
                "google-search-console",
                "Google Search Console resources",
                "Run the Search Console inspectURL query.",
            ),
            operation,
            ConnectionRef::new("google-search-console", CONNECTION_NAME),
            |input: &InspectURLInput| input.clone(),
            BTreeMap::from([("inspected".to_owned(), BranchTarget::to(&complete))]),
        ))?;
        Ok(Self { query, complete })
    }
}

impl Flow for InspectURLFlow {
    type StartInput = InspectURLInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleSearchConsoleInspectURL"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = std::sync::Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(InspectURLFlow::new(queries.inspect_url())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("inspectURL-success")?;
    let queries = provider.client()?;
    let result: URLInspectionResult = support::run_flow(
        || InspectURLFlow::new(queries.inspect_url()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
