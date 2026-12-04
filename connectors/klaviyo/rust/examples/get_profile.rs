// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_klaviyo::{
    Client, GetProfileInput, GetProfileOperation, Profile, new_get_profile_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "klaviyo";

// dex:group group-id:get-profile group-label:"GetProfile"
// dex:explanation text:"Complete the Flow with the selected Klaviyo result."
struct CompleteGetProfile;

impl Step for CompleteGetProfile {
    type Input = QueryResult<Option<Profile>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetProfileFlow {
    query: QueryStep<GetProfileInput, GetProfileOperation>,
    complete: CompleteGetProfile,
}

impl GetProfileFlow {
    fn new(operation: GetProfileOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetProfile;
        let config = QueryStepConfig::new(
            "GetProfile",
            StepAnnotations::new(
                "get-profile",
                "GetProfile",
                "Read the requested Klaviyo profile.",
            ),
            operation,
            ConnectionRef::new("klaviyo", CONNECTION_NAME),
            |input: &GetProfileInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_profile_step(config)?,
            complete,
        })
    }
}

impl Flow for GetProfileFlow {
    type StartInput = GetProfileInput;

    fn flow_type(&self) -> &'static str {
        "RustKlaviyoGetProfile"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetProfileFlow::new(client.get_profile())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::ProfilesApi::start("GetProfile")?;
    let client = fixture.client()?;
    let result: Profile = support::read_once(
        || GetProfileFlow::new(client.get_profile()),
        GetProfileInput {
            id: "sample".into(),
        },
    )?;
    assert_eq!(result.id, "sample");
    fixture.verify();
    Ok(())
}
