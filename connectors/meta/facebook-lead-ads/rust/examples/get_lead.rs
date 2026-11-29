// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_meta_facebook_lead_ads::{
    Client, GetLeadInput, GetLeadOperation, LeadMetadata, new_get_lead_step,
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
// dex:explanation text:"Return the getLead result."
struct ReturnLeadMetadata;

impl Step for ReturnLeadMetadata {
    type Input = QueryResult<Option<LeadMetadata>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetLeadFlow {
    query: QueryStep<GetLeadInput, GetLeadOperation>,
    complete: ReturnLeadMetadata,
}

impl GetLeadFlow {
    fn new(operation: GetLeadOperation) -> Result<Self, ValidationError> {
        let complete = ReturnLeadMetadata;
        let config = QueryStepConfig::new(
            "GetLead",
            StepAnnotations::new(
                "facebook-lead-ads",
                "Facebook Lead Ads",
                "Read the identity of one lead without form answers.",
            ),
            operation,
            ConnectionRef::new("facebook-lead-ads", CONNECTION_NAME),
            |input: &GetLeadInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_lead_step(config)?,
            complete,
        })
    }
}

impl Flow for GetLeadFlow {
    type StartInput = GetLeadInput;

    fn flow_type(&self) -> &'static str {
        "RustFacebookLeadAdsGetLead"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetLeadFlow::new(client.get_lead())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getLead")?;
    let client = fixture.client()?;
    let result: LeadMetadata = support::read_once(
        || GetLeadFlow::new(client.get_lead()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
