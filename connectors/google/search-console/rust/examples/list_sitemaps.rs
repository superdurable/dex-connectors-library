// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_search_console::{
    Client, ListSitemapsInput, ListSitemapsOperation, SitemapsPage, new_list_sitemaps_step,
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
struct ReturnSitemapsPage;

impl Step for ReturnSitemapsPage {
    type Input = QueryResult<Option<SitemapsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListSitemapsFlow {
    query: QueryStep<ListSitemapsInput, ListSitemapsOperation>,
    complete: ReturnSitemapsPage,
}

impl ListSitemapsFlow {
    fn new(operation: ListSitemapsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSitemapsPage;
        // dex:group group-id:google-search-console group-label:"Google Search Console"
        // dex:explanation text:"Read the selected Search Console resource through its OAuth connection."
        let query = new_list_sitemaps_step(QueryStepConfig::new(
            "ListSitemaps",
            StepAnnotations::new(
                "google-search-console",
                "Google Search Console resources",
                "Run the Search Console listSitemaps query.",
            ),
            operation,
            ConnectionRef::new("google-search-console", CONNECTION_NAME),
            |input: &ListSitemapsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        ))?;
        Ok(Self { query, complete })
    }
}

impl Flow for ListSitemapsFlow {
    type StartInput = ListSitemapsInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleSearchConsoleListSitemaps"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = std::sync::Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListSitemapsFlow::new(queries.list_sitemaps())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listSitemaps-success")?;
    let queries = provider.client()?;
    let result: SitemapsPage = support::run_flow(
        || ListSitemapsFlow::new(queries.list_sitemaps()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
