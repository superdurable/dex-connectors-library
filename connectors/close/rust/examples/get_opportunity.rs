// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, GetOpportunityInput, GetOpportunityOperation, Opportunity, new_get_opportunity_step,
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
struct GetOpportunityRequest {
    opportunity_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteGetOpportunity;

impl Step for CompleteGetOpportunity {
    type Input = QueryResult<Option<Opportunity>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the selected opportunity from Close."
struct PrepareGetOpportunity {
    query: Arc<QueryStep<GetOpportunityInput, GetOpportunityOperation>>,
}
impl Step for PrepareGetOpportunity {
    type Input = GetOpportunityRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = GetOpportunityInput {
            opportunity_id: input.opportunity_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetOpportunityInput, GetOpportunityOperation>,
        >(&self.query, query_input))
    }
}

struct GetOpportunityFlow {
    start: PrepareGetOpportunity,
    query: Arc<QueryStep<GetOpportunityInput, GetOpportunityOperation>>,
    complete: CompleteGetOpportunity,
}

impl GetOpportunityFlow {
    fn new(operation: GetOpportunityOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetOpportunity;
        let config = QueryStepConfig::new(
            "GetOpportunity",
            StepAnnotations::new(
                "close",
                "GetOpportunity",
                "Read the selected opportunity from Close.",
            ),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &GetOpportunityInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_opportunity_step(config)?);
        Ok(Self {
            start: PrepareGetOpportunity {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetOpportunityFlow {
    type StartInput = GetOpportunityRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseGetOpportunity"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetOpportunityInput, GetOpportunityOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetOpportunityFlow::new(client.get_opportunity())?)
}

#[test]
fn retries_and_returns_get_opportunity() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("getOpportunity")?;
    let client = provider.client()?;
    let result: Opportunity = support::read_once(
        || GetOpportunityFlow::new(client.get_opportunity()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
