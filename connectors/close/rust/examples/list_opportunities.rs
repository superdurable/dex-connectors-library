// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, ListOpportunitiesInput, ListOpportunitiesOperation, OpportunityPage,
    new_list_opportunities_step,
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
struct ListOpportunitiesRequest {
    lead_id: String,
    #[serde(default)]
    skip: i64,
    #[serde(default)]
    limit: i64,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteListOpportunities;

impl Step for CompleteListOpportunities {
    type Input = QueryResult<Option<OpportunityPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read a page of opportunities from Close."
struct PrepareListOpportunities {
    query: Arc<QueryStep<ListOpportunitiesInput, ListOpportunitiesOperation>>,
}
impl Step for PrepareListOpportunities {
    type Input = ListOpportunitiesRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = ListOpportunitiesInput {
            lead_id: input.lead_id,
            skip: input.skip,
            limit: input.limit,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListOpportunitiesInput, ListOpportunitiesOperation>,
        >(&self.query, query_input))
    }
}

struct ListOpportunitiesFlow {
    start: PrepareListOpportunities,
    query: Arc<QueryStep<ListOpportunitiesInput, ListOpportunitiesOperation>>,
    complete: CompleteListOpportunities,
}

impl ListOpportunitiesFlow {
    fn new(operation: ListOpportunitiesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListOpportunities;
        let config = QueryStepConfig::new(
            "ListOpportunities",
            StepAnnotations::new(
                "close",
                "ListOpportunities",
                "Read a page of opportunities from Close.",
            ),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &ListOpportunitiesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_opportunities_step(config)?);
        Ok(Self {
            start: PrepareListOpportunities {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListOpportunitiesFlow {
    type StartInput = ListOpportunitiesRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseListOpportunities"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListOpportunitiesInput, ListOpportunitiesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListOpportunitiesFlow::new(client.list_opportunities())?)
}

#[test]
fn retries_and_returns_list_opportunities() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listOpportunities")?;
    let client = provider.client()?;
    let result: OpportunityPage = support::read_once(
        || ListOpportunitiesFlow::new(client.list_opportunities()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
