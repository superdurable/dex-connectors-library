// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_suxin::{
    Client, ListOrganizationsInput, ListOrganizationsOperation, ListOrganizationsOutput,
    new_list_organizations_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "suxin";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct OrganizationRequest {}

// dex:group group-id:suxin group-label:"Suxin"
// dex:explanation text:"Complete the Flow with the selected Suxin result."
struct CompleteListOrganizations;

impl Step for CompleteListOrganizations {
    type Input = QueryResult<Option<ListOrganizationsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:suxin group-label:"Suxin"
// dex:explanation text:"Map the caller's selection to the Suxin query."
struct PrepareListOrganizations {
    query: Arc<QueryStep<ListOrganizationsInput, ListOrganizationsOperation>>,
}
impl Step for PrepareListOrganizations {
    type Input = OrganizationRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListOrganizationsInput {};
        Ok(StepDecision::go_to::<
            QueryStep<ListOrganizationsInput, ListOrganizationsOperation>,
        >(&self.query, filters))
    }
}

struct ListOrganizationsFlow {
    start: PrepareListOrganizations,
    query: Arc<QueryStep<ListOrganizationsInput, ListOrganizationsOperation>>,
    complete: CompleteListOrganizations,
}

impl ListOrganizationsFlow {
    fn new(operation: ListOrganizationsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListOrganizations;
        let config = QueryStepConfig::new(
            "ListOrganizations",
            StepAnnotations::new("suxin", "ListOrganizations", "Read the organization list."),
            operation,
            ConnectionRef::new("suxin", CONNECTION_NAME),
            |input: &ListOrganizationsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_organizations_step(config)?);
        Ok(Self {
            start: PrepareListOrganizations {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListOrganizationsFlow {
    type StartInput = OrganizationRequest;

    fn flow_type(&self) -> &'static str {
        "RustSuxinListOrganizations"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListOrganizationsInput, ListOrganizationsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListOrganizationsFlow::new(client.list_organizations())?)
}

#[test]
fn retries_and_returns_list_organizations() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: ListOrganizationsOutput = support::read_once(
        || ListOrganizationsFlow::new(client.list_organizations()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 4);
    Ok(())
}
