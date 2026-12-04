// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{Client, HarvestQuery, ListUsersInput, UserPage, new_list_users_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "harvest";

// dex:group group-id:harvest-read group-label:"Harvest records"
// dex:explanation text:"Return the requested users page."
struct ReturnHarvestRead;

impl Step for ReturnHarvestRead {
    type Input = QueryResult<Option<UserPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListUsersFlow {
    query: QueryStep<ListUsersInput, HarvestQuery<ListUsersInput, UserPage>>,
    complete: ReturnHarvestRead,
}

impl ListUsersFlow {
    fn new(operation: HarvestQuery<ListUsersInput, UserPage>) -> Result<Self, ValidationError> {
        let complete = ReturnHarvestRead;
        let config = QueryStepConfig::new(
            "ListUsers",
            StepAnnotations::new(
                "harvest-read",
                "Harvest records",
                "Read the selected page of users.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &ListUsersInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_users_step(config)?,
            complete,
        })
    }
}

impl Flow for ListUsersFlow {
    type StartInput = ListUsersInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestListUsers"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListUsersFlow::new(client.list_users())?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, UserPage>("listUsers", |client| {
        ListUsersFlow::new(client.list_users())
    })
}
