// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_meta_facebook_lead_ads::{
    Client, LeadFormsPage, ListLeadFormsInput, ListLeadFormsOperation, new_list_lead_forms_step,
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
// dex:explanation text:"Return the listLeadForms result."
struct ReturnLeadFormsPage;

impl Step for ReturnLeadFormsPage {
    type Input = QueryResult<Option<LeadFormsPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListLeadFormsFlow {
    query: QueryStep<ListLeadFormsInput, ListLeadFormsOperation>,
    complete: ReturnLeadFormsPage,
}

impl ListLeadFormsFlow {
    fn new(operation: ListLeadFormsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnLeadFormsPage;
        let config = QueryStepConfig::new(
            "ListLeadForms",
            StepAnnotations::new(
                "facebook-lead-ads",
                "Facebook Lead Ads",
                "List one page of form identities for a Facebook Page.",
            ),
            operation,
            ConnectionRef::new("facebook-lead-ads", CONNECTION_NAME),
            |input: &ListLeadFormsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_lead_forms_step(config)?,
            complete,
        })
    }
}

impl Flow for ListLeadFormsFlow {
    type StartInput = ListLeadFormsInput;

    fn flow_type(&self) -> &'static str {
        "RustFacebookLeadAdsListLeadForms"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListLeadFormsFlow::new(client.list_lead_forms())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listLeadForms")?;
    let client = fixture.client()?;
    let result: LeadFormsPage = support::read_once(
        || ListLeadFormsFlow::new(client.list_lead_forms()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
