// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_klaviyo::{
    Client, ListProfilesInput, ListProfilesOperation, ProfilesPage, new_list_profiles_step,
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

// dex:group group-id:list-profiles group-label:"ListProfiles"
// dex:explanation text:"Complete the Flow with the selected Klaviyo result."
struct CompleteListProfiles;

impl Step for CompleteListProfiles {
    type Input = QueryResult<Option<ProfilesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListProfilesFlow {
    query: QueryStep<ListProfilesInput, ListProfilesOperation>,
    complete: CompleteListProfiles,
}

impl ListProfilesFlow {
    fn new(operation: ListProfilesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListProfiles;
        let config = QueryStepConfig::new(
            "ListProfiles",
            StepAnnotations::new(
                "list-profiles",
                "ListProfiles",
                "Read one page of Klaviyo profiles.",
            ),
            operation,
            ConnectionRef::new("klaviyo", CONNECTION_NAME),
            |input: &ListProfilesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_profiles_step(config)?,
            complete,
        })
    }
}

impl Flow for ListProfilesFlow {
    type StartInput = ListProfilesInput;

    fn flow_type(&self) -> &'static str {
        "RustKlaviyoListProfiles"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListProfilesFlow::new(client.list_profiles())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::ProfilesApi::start("ListProfiles")?;
    let client = fixture.client()?;
    let result: ProfilesPage = support::read_once(
        || ListProfilesFlow::new(client.list_profiles()),
        ListProfilesInput {
            page_size: 2,
            ..Default::default()
        },
    )?;
    assert_eq!(result.profiles.len(), 1);
    assert_eq!(result.next_cursor, "second+/=");
    fixture.verify();
    Ok(())
}
