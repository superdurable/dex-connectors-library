// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_search_console::{
    Client, GetSiteInput, GetSiteOperation, Site, new_get_site_step,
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
struct ReturnSite;

impl Step for ReturnSite {
    type Input = QueryResult<Option<Site>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetSiteFlow {
    query: QueryStep<GetSiteInput, GetSiteOperation>,
    complete: ReturnSite,
}

impl GetSiteFlow {
    fn new(operation: GetSiteOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSite;
        // dex:group group-id:google-search-console group-label:"Google Search Console"
        // dex:explanation text:"Read the selected Search Console resource through its OAuth connection."
        let query = new_get_site_step(QueryStepConfig::new(
            "GetSite",
            StepAnnotations::new(
                "google-search-console",
                "Google Search Console resources",
                "Run the Search Console getSite query.",
            ),
            operation,
            ConnectionRef::new("google-search-console", CONNECTION_NAME),
            |input: &GetSiteInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        ))?;
        Ok(Self { query, complete })
    }
}

impl Flow for GetSiteFlow {
    type StartInput = GetSiteInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleSearchConsoleGetSite"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = std::sync::Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetSiteFlow::new(queries.get_site())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getSite-success")?;
    let queries = provider.client()?;
    let result: Site = support::run_flow(
        || GetSiteFlow::new(queries.get_site()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
