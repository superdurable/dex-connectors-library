// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, LeadPage, ListLeadsInput, ListLeadsOperation, new_list_leads_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "close";

/// Start input for the Close query.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListLeadsRequest {
    #[serde(default)]
    skip: i64,
    #[serde(default)]
    limit: i64,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteListLeads;

impl Step for CompleteListLeads {
    type Input = QueryResult<Option<LeadPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read a page of leads from Close."
struct PrepareListLeads {
    query: Arc<QueryStep<ListLeadsInput, ListLeadsOperation>>,
}
impl Step for PrepareListLeads {
    type Input = ListLeadsRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = ListLeadsInput {
            skip: input.skip,
            limit: input.limit,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListLeadsInput, ListLeadsOperation>,
        >(&self.query, query_input))
    }
}

struct ListLeadsFlow {
    start: PrepareListLeads,
    query: Arc<QueryStep<ListLeadsInput, ListLeadsOperation>>,
    complete: CompleteListLeads,
}

impl ListLeadsFlow {
    fn new(operation: ListLeadsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListLeads;
        let config = QueryStepConfig::new(
            "ListLeads",
            StepAnnotations::new("close", "ListLeads", "Read a page of leads from Close."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &ListLeadsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_leads_step(config)?);
        Ok(Self {
            start: PrepareListLeads {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListLeadsFlow {
    type StartInput = ListLeadsRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseListLeads"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListLeadsInput, ListLeadsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListLeadsFlow::new(client.list_leads())?)
}

#[test]
fn retries_and_returns_list_leads() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listLeads")?;
    let client = provider.client()?;
    let result: LeadPage = support::read_once(
        || ListLeadsFlow::new(client.list_leads()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
