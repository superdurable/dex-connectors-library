// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_hootsuite::{
    Client, ListSocialProfilesInput, ListSocialProfilesOperation, SocialProfilesPage,
    new_list_social_profiles_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "hootsuite";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListSocialProfilesRequest {}

// dex:group group-id:hootsuite group-label:"Hootsuite"
// dex:explanation text:"Complete the Flow with the selected Hootsuite result."
struct CompleteListSocialProfiles;

impl Step for CompleteListSocialProfiles {
    type Input = QueryResult<Option<SocialProfilesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:hootsuite group-label:"Hootsuite"
// dex:explanation text:"Read social profiles visible to the connected Hootsuite user."
struct PrepareListSocialProfiles {
    query: Arc<QueryStep<ListSocialProfilesInput, ListSocialProfilesOperation>>,
}
impl Step for PrepareListSocialProfiles {
    type Input = ListSocialProfilesRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ListSocialProfilesInput, ListSocialProfilesOperation>,
        >(&self.query, ListSocialProfilesInput {}))
    }
}

struct ListSocialProfilesFlow {
    start: PrepareListSocialProfiles,
    query: Arc<QueryStep<ListSocialProfilesInput, ListSocialProfilesOperation>>,
    complete: CompleteListSocialProfiles,
}

impl ListSocialProfilesFlow {
    fn new(operation: ListSocialProfilesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListSocialProfiles;
        let config = QueryStepConfig::new(
            "ListSocialProfiles",
            StepAnnotations::new(
                "hootsuite",
                "ListSocialProfiles",
                "Read social profiles visible to the connected Hootsuite user.",
            ),
            operation,
            ConnectionRef::new("hootsuite", CONNECTION_NAME),
            |input: &ListSocialProfilesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_social_profiles_step(config)?);
        Ok(Self {
            start: PrepareListSocialProfiles {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListSocialProfilesFlow {
    type StartInput = ListSocialProfilesRequest;

    fn flow_type(&self) -> &'static str {
        "RustHootsuiteListSocialProfiles"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListSocialProfilesInput, ListSocialProfilesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListSocialProfilesFlow::new(client.list_social_profiles())?)
}

#[test]
fn retries_and_returns_list_social_profiles() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listSocialProfiles")?;
    let client = provider.client()?;
    let result: SocialProfilesPage = support::read_once(
        || ListSocialProfilesFlow::new(client.list_social_profiles()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
