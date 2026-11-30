// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_customerio::{
    CampaignsPage, Client, ListCampaignsInput, ListCampaignsOperation, new_list_campaigns_step,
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
struct ListCampaignsRequest {}

// dex:group group-id:customerio group-label:"Customerio"
// dex:explanation text:"Complete the Flow with the selected Customerio result."
struct CompleteListCampaigns;

impl Step for CompleteListCampaigns {
    type Input = QueryResult<Option<CampaignsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:customerio group-label:"Customerio"
// dex:explanation text:"List workspace campaigns."
struct PrepareListCampaigns {
    query: Arc<QueryStep<ListCampaignsInput, ListCampaignsOperation>>,
}
impl Step for PrepareListCampaigns {
    type Input = ListCampaignsRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = ListCampaignsInput {};
        Ok(StepDecision::go_to::<
            QueryStep<ListCampaignsInput, ListCampaignsOperation>,
        >(&self.query, query_input))
    }
}

struct ListCampaignsFlow {
    start: PrepareListCampaigns,
    query: Arc<QueryStep<ListCampaignsInput, ListCampaignsOperation>>,
    complete: CompleteListCampaigns,
}

impl ListCampaignsFlow {
    fn new(operation: ListCampaignsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListCampaigns;
        let config = QueryStepConfig::new(
            "ListCampaigns",
            StepAnnotations::new("customerio", "ListCampaigns", "List workspace campaigns."),
            operation,
            ConnectionRef::new("customerio", CONNECTION_NAME),
            |input: &ListCampaignsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_campaigns_step(config)?);
        Ok(Self {
            start: PrepareListCampaigns {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListCampaignsFlow {
    type StartInput = ListCampaignsRequest;

    fn flow_type(&self) -> &'static str {
        "RustCustomerioListCampaigns"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListCampaignsInput, ListCampaignsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListCampaignsFlow::new(client.list_campaigns())?)
}

#[test]
fn retries_and_returns_list_campaigns() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::AppApi::start("listCampaigns")?;
    let client = provider.client()?;
    let result: CampaignsPage = support::read_once(
        || ListCampaignsFlow::new(client.list_campaigns()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
