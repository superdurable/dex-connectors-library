// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_netlify::{
    Client, DeploysPage, ListDeploysInput, ListDeploysOperation, new_list_deploys_step,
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
struct ListDeploysRequest {
    site_id: String,
}

// dex:group group-id:close group-label:"Netlify"
// dex:explanation text:"Complete the Flow with the selected Netlify result."
struct CompleteListDeploys;

impl Step for CompleteListDeploys {
    type Input = QueryResult<Option<DeploysPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Netlify"
// dex:explanation text:"List deploys belonging to a site."
struct PrepareListDeploys {
    query: Arc<QueryStep<ListDeploysInput, ListDeploysOperation>>,
}
impl Step for PrepareListDeploys {
    type Input = ListDeploysRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ListDeploysInput, ListDeploysOperation>,
        >(
            &self.query,
            ListDeploysInput {
                site_id: input.site_id,
            },
        ))
    }
}

struct ListDeploysFlow {
    start: PrepareListDeploys,
    query: Arc<QueryStep<ListDeploysInput, ListDeploysOperation>>,
    complete: CompleteListDeploys,
}

impl ListDeploysFlow {
    fn new(operation: ListDeploysOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListDeploys;
        let config = QueryStepConfig::new(
            "ListDeploys",
            StepAnnotations::new(
                "netlify",
                "ListDeploys",
                "List deploys belonging to a site.",
            ),
            operation,
            ConnectionRef::new("netlify", CONNECTION_NAME),
            |input: &ListDeploysInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_deploys_step(config)?);
        Ok(Self {
            start: PrepareListDeploys {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListDeploysFlow {
    type StartInput = ListDeploysRequest;

    fn flow_type(&self) -> &'static str {
        "RustNetlifyListDeploys"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListDeploysInput, ListDeploysOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListDeploysFlow::new(client.list_deploys())?)
}

#[test]
fn retries_and_returns_list_deploys() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listDeploys")?;
    let client = provider.client()?;
    let result: DeploysPage = support::read_once(
        || ListDeploysFlow::new(client.list_deploys()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
