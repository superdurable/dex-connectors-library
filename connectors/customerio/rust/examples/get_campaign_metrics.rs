// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_customerio::{
    CampaignMetrics, Client, GetCampaignMetricsInput, GetCampaignMetricsOperation,
    new_get_campaign_metrics_step,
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
struct GetCampaignMetricsRequest {
    campaign_id: i64,
    start_unix: i64,
    end_unix: i64,
    resolution: String,
}

// dex:group group-id:customerio group-label:"Customerio"
// dex:explanation text:"Complete the Flow with the selected Customerio result."
struct CompleteGetCampaignMetrics;

impl Step for CompleteGetCampaignMetrics {
    type Input = QueryResult<Option<CampaignMetrics>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:customerio group-label:"Customerio"
// dex:explanation text:"Read campaign metrics for a UTC window."
struct PrepareGetCampaignMetrics {
    query: Arc<QueryStep<GetCampaignMetricsInput, GetCampaignMetricsOperation>>,
}
impl Step for PrepareGetCampaignMetrics {
    type Input = GetCampaignMetricsRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = GetCampaignMetricsInput {
            campaign_id: input.campaign_id,
            start_unix: input.start_unix,
            end_unix: input.end_unix,
            resolution: input.resolution,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetCampaignMetricsInput, GetCampaignMetricsOperation>,
        >(&self.query, query_input))
    }
}

struct GetCampaignMetricsFlow {
    start: PrepareGetCampaignMetrics,
    query: Arc<QueryStep<GetCampaignMetricsInput, GetCampaignMetricsOperation>>,
    complete: CompleteGetCampaignMetrics,
}

impl GetCampaignMetricsFlow {
    fn new(operation: GetCampaignMetricsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetCampaignMetrics;
        let config = QueryStepConfig::new(
            "GetCampaignMetrics",
            StepAnnotations::new(
                "customerio",
                "GetCampaignMetrics",
                "Read campaign metrics for a UTC window.",
            ),
            operation,
            ConnectionRef::new("customerio", CONNECTION_NAME),
            |input: &GetCampaignMetricsInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_campaign_metrics_step(config)?);
        Ok(Self {
            start: PrepareGetCampaignMetrics {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetCampaignMetricsFlow {
    type StartInput = GetCampaignMetricsRequest;

    fn flow_type(&self) -> &'static str {
        "RustCustomerioGetCampaignMetrics"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetCampaignMetricsInput, GetCampaignMetricsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCampaignMetricsFlow::new(client.get_campaign_metrics())?)
}

#[test]
fn retries_and_returns_get_campaign_metrics() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::AppApi::start("getCampaignMetrics")?;
    let client = provider.client()?;
    let result: CampaignMetrics = support::read_once(
        || GetCampaignMetricsFlow::new(client.get_campaign_metrics()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
