// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_netlify::{Client, GetSiteInput, GetSiteOperation, Site, new_get_site_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "netlify";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetSiteRequest {
    site_id: String,
}

// dex:group group-id:close group-label:"Netlify"
// dex:explanation text:"Complete the Flow with the selected Netlify result."
struct CompleteGetSite;

impl Step for CompleteGetSite {
    type Input = QueryResult<Option<Site>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Netlify"
// dex:explanation text:"Read the selected Netlify site."
struct PrepareGetSite {
    query: Arc<QueryStep<GetSiteInput, GetSiteOperation>>,
}
impl Step for PrepareGetSite {
    type Input = GetSiteRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetSiteInput, GetSiteOperation>,
        >(
            &self.query,
            GetSiteInput {
                site_id: input.site_id,
            },
        ))
    }
}

struct GetSiteFlow {
    start: PrepareGetSite,
    query: Arc<QueryStep<GetSiteInput, GetSiteOperation>>,
    complete: CompleteGetSite,
}

impl GetSiteFlow {
    fn new(operation: GetSiteOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetSite;
        let config = QueryStepConfig::new(
            "GetSite",
            StepAnnotations::new("netlify", "GetSite", "Read the selected Netlify site."),
            operation,
            ConnectionRef::new("netlify", CONNECTION_NAME),
            |input: &GetSiteInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_site_step(config)?);
        Ok(Self {
            start: PrepareGetSite {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetSiteFlow {
    type StartInput = GetSiteRequest;

    fn flow_type(&self) -> &'static str {
        "RustNetlifyGetSite"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetSiteInput, GetSiteOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetSiteFlow::new(client.get_site())?)
}

#[test]
fn retries_and_returns_get_site() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("getSite")?;
    let client = provider.client()?;
    let result: Site = support::read_once(
        || GetSiteFlow::new(client.get_site()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
