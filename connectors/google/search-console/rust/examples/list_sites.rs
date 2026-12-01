// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_search_console::{
    Client, ListSitesInput, ListSitesOperation, SitesPage, new_list_sites_step,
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
struct ReturnSitesPage;

impl Step for ReturnSitesPage {
    type Input = QueryResult<Option<SitesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListSitesFlow {
    query: QueryStep<ListSitesInput, ListSitesOperation>,
    complete: ReturnSitesPage,
}

impl ListSitesFlow {
    fn new(operation: ListSitesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSitesPage;
        // dex:group group-id:google-search-console group-label:"Google Search Console"
        // dex:explanation text:"Read the selected Search Console resource through its OAuth connection."
        let query = new_list_sites_step(QueryStepConfig::new(
            "ListSites",
            StepAnnotations::new(
                "google-search-console",
                "Google Search Console resources",
                "Run the Search Console listSites query.",
            ),
            operation,
            ConnectionRef::new("google-search-console", CONNECTION_NAME),
            |input: &ListSitesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        ))?;
        Ok(Self { query, complete })
    }
}

impl Flow for ListSitesFlow {
    type StartInput = ListSitesInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleSearchConsoleListSites"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = std::sync::Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListSitesFlow::new(queries.list_sites())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listSites-listed")?;
    let queries = provider.client()?;
    let result: SitesPage = support::run_flow(
        || ListSitesFlow::new(queries.list_sites()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
