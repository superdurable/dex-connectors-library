// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_customerio::{
    CampaignSummary, Client, GetCampaignInput, GetCampaignOperation, new_get_campaign_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "customerio";

/// Start input for the Customer.io query.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetCampaignRequest {
    campaign_id: i64,
}

// dex:group group-id:customerio group-label:"Customerio"
// dex:explanation text:"Complete the Flow with the selected Customerio result."
struct CompleteGetCampaign;

impl Step for CompleteGetCampaign {
    type Input = QueryResult<Option<CampaignSummary>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:customerio group-label:"Customerio"
// dex:explanation text:"Read the selected campaign."
struct PrepareGetCampaign {
    query: Arc<QueryStep<GetCampaignInput, GetCampaignOperation>>,
}
impl Step for PrepareGetCampaign {
    type Input = GetCampaignRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = GetCampaignInput {
            campaign_id: input.campaign_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetCampaignInput, GetCampaignOperation>,
        >(&self.query, query_input))
    }
}

struct GetCampaignFlow {
    start: PrepareGetCampaign,
    query: Arc<QueryStep<GetCampaignInput, GetCampaignOperation>>,
    complete: CompleteGetCampaign,
}

impl GetCampaignFlow {
    fn new(operation: GetCampaignOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetCampaign;
        let config = QueryStepConfig::new(
            "GetCampaign",
            StepAnnotations::new("customerio", "GetCampaign", "Read the selected campaign."),
            operation,
            ConnectionRef::new("customerio", CONNECTION_NAME),
            |input: &GetCampaignInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_campaign_step(config)?);
        Ok(Self {
            start: PrepareGetCampaign {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetCampaignFlow {
    type StartInput = GetCampaignRequest;

    fn flow_type(&self) -> &'static str {
        "RustCustomerioGetCampaign"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetCampaignInput, GetCampaignOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCampaignFlow::new(client.get_campaign())?)
}

#[test]
fn retries_and_returns_get_campaign() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::AppApi::start("getCampaign")?;
    let client = provider.client()?;
    let result: CampaignSummary = support::read_once(
        || GetCampaignFlow::new(client.get_campaign()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
