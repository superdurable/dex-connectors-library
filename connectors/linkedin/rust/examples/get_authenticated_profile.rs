// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_linkedin::{
    AuthenticatedProfile, Client, GetAuthenticatedProfileInput, GetAuthenticatedProfileOperation,
    new_get_authenticated_profile_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "linkedin-profile";

// dex:group group-id:profile group-label:"GetAuthenticatedProfile"
// dex:explanation text:"Return the verified member profile."
struct CompleteGetAuthenticatedProfile;

impl Step for CompleteGetAuthenticatedProfile {
    type Input = QueryResult<Option<AuthenticatedProfile>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:linkedin group-label:"LinkedIn"
// dex:explanation text:"Read the member associated with the configured connection."
struct PrepareGetAuthenticatedProfile {
    query: Arc<QueryStep<GetAuthenticatedProfileInput, GetAuthenticatedProfileOperation>>,
}
impl Step for PrepareGetAuthenticatedProfile {
    type Input = GetAuthenticatedProfileInput;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetAuthenticatedProfileInput, GetAuthenticatedProfileOperation>,
        >(&self.query, input))
    }
}

struct GetAuthenticatedProfileFlow {
    start: PrepareGetAuthenticatedProfile,
    query: Arc<QueryStep<GetAuthenticatedProfileInput, GetAuthenticatedProfileOperation>>,
    complete: CompleteGetAuthenticatedProfile,
}

impl GetAuthenticatedProfileFlow {
    fn new(operation: GetAuthenticatedProfileOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetAuthenticatedProfile;
        let config = QueryStepConfig::new(
            "GetAuthenticatedProfile",
            StepAnnotations::new(
                "profile",
                "GetAuthenticatedProfile",
                "Read verified claims for the connected member.",
            ),
            operation,
            ConnectionRef::new("linkedin", CONNECTION_NAME),
            |input: &GetAuthenticatedProfileInput| input.clone(),
            BTreeMap::from([("profileLoaded".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_authenticated_profile_step(config)?);
        Ok(Self {
            start: PrepareGetAuthenticatedProfile {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetAuthenticatedProfileFlow {
    type StartInput = GetAuthenticatedProfileInput;

    fn flow_type(&self) -> &'static str {
        "RustLinkedInGetAuthenticatedProfile"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetAuthenticatedProfileInput, GetAuthenticatedProfileOperation>>(
                &self.query,
            )
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetAuthenticatedProfileFlow::new(
        client.get_authenticated_profile(),
    )?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new("loaded"));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: AuthenticatedProfile = support::read_once(
            || GetAuthenticatedProfileFlow::new(client.get_authenticated_profile()),
            serde_json::from_value(fixture.scenario["input"].clone())?,
        )?;
        assert_eq!(
            serde_json::to_value(result)?,
            fixture.scenario["expected"]["output"]
        );
        assert_eq!(
            fixture.calls.load(std::sync::atomic::Ordering::SeqCst),
            run + 1
        );
        if run == 1 {
            use dex_connectors_sdk::projectconfig::{ConnectionKey, CredentialMaterial};
            connections.replace_credential(
                &ConnectionKey::new("linkedin", "linkedin-profile"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"access_token":"rotated-token"}),
                    )?,
                    expires_at: None,
                    auth_method: "oauth2".into(),
                },
            )?;
        }
    }
    Ok(())
}
