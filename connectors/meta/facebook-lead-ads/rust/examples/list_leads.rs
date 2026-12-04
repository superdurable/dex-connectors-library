// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_meta_facebook_lead_ads::{
    Client, LeadsPage, ListLeadsInput, ListLeadsOperation, new_list_leads_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "facebook-lead-ads";

// dex:group group-id:facebook-lead-ads group-label:"Facebook Lead Ads"
// dex:explanation text:"Return the listLeads result."
struct ReturnLeadsPage;

impl Step for ReturnLeadsPage {
    type Input = QueryResult<Option<LeadsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListLeadsFlow {
    query: QueryStep<ListLeadsInput, ListLeadsOperation>,
    complete: ReturnLeadsPage,
}

impl ListLeadsFlow {
    fn new(operation: ListLeadsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnLeadsPage;
        let config = QueryStepConfig::new(
            "ListLeads",
            StepAnnotations::new(
                "facebook-lead-ads",
                "Facebook Lead Ads",
                "List one page of lead identities for a form.",
            ),
            operation,
            ConnectionRef::new("facebook-lead-ads", CONNECTION_NAME),
            |input: &ListLeadsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_leads_step(config)?,
            complete,
        })
    }
}

impl Flow for ListLeadsFlow {
    type StartInput = ListLeadsInput;

    fn flow_type(&self) -> &'static str {
        "RustFacebookLeadAdsListLeads"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListLeadsFlow::new(client.list_leads())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listLeads")?;
    let client = fixture.client()?;
    let result: LeadsPage = support::read_once(
        || ListLeadsFlow::new(client.list_leads()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
