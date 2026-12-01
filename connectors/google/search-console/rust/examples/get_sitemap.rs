// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_search_console::{
    Client, GetSitemapInput, GetSitemapOperation, Sitemap, new_get_sitemap_step,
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
struct ReturnSitemap;

impl Step for ReturnSitemap {
    type Input = QueryResult<Option<Sitemap>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetSitemapFlow {
    query: QueryStep<GetSitemapInput, GetSitemapOperation>,
    complete: ReturnSitemap,
}

impl GetSitemapFlow {
    fn new(operation: GetSitemapOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSitemap;
        // dex:group group-id:google-search-console group-label:"Google Search Console"
        // dex:explanation text:"Read the selected Search Console resource through its OAuth connection."
        let query = new_get_sitemap_step(QueryStepConfig::new(
            "GetSitemap",
            StepAnnotations::new(
                "google-search-console",
                "Google Search Console resources",
                "Run the Search Console getSitemap query.",
            ),
            operation,
            ConnectionRef::new("google-search-console", CONNECTION_NAME),
            |input: &GetSitemapInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        ))?;
        Ok(Self { query, complete })
    }
}

impl Flow for GetSitemapFlow {
    type StartInput = GetSitemapInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleSearchConsoleGetSitemap"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = std::sync::Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetSitemapFlow::new(queries.get_sitemap())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getSitemap-success")?;
    let queries = provider.client()?;
    let result: Sitemap = support::run_flow(
        || GetSitemapFlow::new(queries.get_sitemap()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
