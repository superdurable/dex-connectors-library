// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_netlify::{
    Client, ListSitesInput, ListSitesOperation, SitesPage, new_list_sites_step,
};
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
struct ListSitesRequest {}

// dex:group group-id:close group-label:"Netlify"
// dex:explanation text:"Complete the Flow with the selected Netlify result."
struct CompleteListSites;

impl Step for CompleteListSites {
    type Input = QueryResult<Option<SitesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Netlify"
// dex:explanation text:"List the first page of accessible sites."
struct PrepareListSites {
    query: Arc<QueryStep<ListSitesInput, ListSitesOperation>>,
}
impl Step for PrepareListSites {
    type Input = ListSitesRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ListSitesInput, ListSitesOperation>,
        >(&self.query, ListSitesInput {}))
    }
}

struct ListSitesFlow {
    start: PrepareListSites,
    query: Arc<QueryStep<ListSitesInput, ListSitesOperation>>,
    complete: CompleteListSites,
}

impl ListSitesFlow {
    fn new(operation: ListSitesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListSites;
        let config = QueryStepConfig::new(
            "ListSites",
            StepAnnotations::new(
                "netlify",
                "ListSites",
                "List the first page of accessible sites.",
            ),
            operation,
            ConnectionRef::new("netlify", CONNECTION_NAME),
            |input: &ListSitesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_sites_step(config)?);
        Ok(Self {
            start: PrepareListSites {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListSitesFlow {
    type StartInput = ListSitesRequest;

    fn flow_type(&self) -> &'static str {
        "RustNetlifyListSites"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListSitesInput, ListSitesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListSitesFlow::new(client.list_sites())?)
}

#[test]
fn retries_and_returns_list_sites() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listSites")?;
    let client = provider.client()?;
    let result: SitesPage = support::read_once(
        || ListSitesFlow::new(client.list_sites()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
