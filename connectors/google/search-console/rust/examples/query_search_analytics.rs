// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_search_console::{
    Client, QuerySearchAnalyticsInput, QuerySearchAnalyticsOperation, SearchAnalyticsResult,
    new_query_search_analytics_step,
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
struct ReturnSearchAnalyticsResult;

impl Step for ReturnSearchAnalyticsResult {
    type Input = QueryResult<Option<SearchAnalyticsResult>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct QuerySearchAnalyticsFlow {
    query: QueryStep<QuerySearchAnalyticsInput, QuerySearchAnalyticsOperation>,
    complete: ReturnSearchAnalyticsResult,
}

impl QuerySearchAnalyticsFlow {
    fn new(operation: QuerySearchAnalyticsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSearchAnalyticsResult;
        // dex:group group-id:google-search-console group-label:"Google Search Console"
        // dex:explanation text:"Read the selected Search Console resource through its OAuth connection."
        let query = new_query_search_analytics_step(QueryStepConfig::new(
            "QuerySearchAnalytics",
            StepAnnotations::new(
                "google-search-console",
                "Google Search Console resources",
                "Run the Search Console querySearchAnalytics query.",
            ),
            operation,
            ConnectionRef::new("google-search-console", CONNECTION_NAME),
            |input: &QuerySearchAnalyticsInput| input.clone(),
            BTreeMap::from([("queried".to_owned(), BranchTarget::to(&complete))]),
        ))?;
        Ok(Self { query, complete })
    }
}

impl Flow for QuerySearchAnalyticsFlow {
    type StartInput = QuerySearchAnalyticsInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleSearchConsoleQuerySearchAnalytics"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = std::sync::Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QuerySearchAnalyticsFlow::new(
        queries.query_search_analytics(),
    )?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("querySearchAnalytics-success")?;
    let queries = provider.client()?;
    let result: SearchAnalyticsResult = support::run_flow(
        || QuerySearchAnalyticsFlow::new(queries.query_search_analytics()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        serde_json::to_value(serde_json::from_value::<SearchAnalyticsResult>(
            provider.scenario["expected"]["output"].clone()
        )?)?
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
