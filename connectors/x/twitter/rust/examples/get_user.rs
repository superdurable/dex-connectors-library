// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_x_twitter::{
    Client, GetUserInput, GetUserOperation, UserMetadata, new_get_user_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "x-twitter";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetUserRequest {
    username: String,
}

// dex:group group-id:get-user group-label:"GetUser"
// dex:explanation text:"Complete the Flow with the selected X result."
struct CompleteGetUser;

impl Step for CompleteGetUser {
    type Input = QueryResult<Option<UserMetadata>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:x-twitter group-label:"X"
// dex:explanation text:"Map the caller's selection to the X query."
struct PrepareGetUser {
    query: Arc<QueryStep<GetUserInput, GetUserOperation>>,
}
impl Step for PrepareGetUser {
    type Input = GetUserRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetUserInput {
            username: request.username,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetUserInput, GetUserOperation>,
        >(&self.query, filters))
    }
}

struct GetUserFlow {
    start: PrepareGetUser,
    query: Arc<QueryStep<GetUserInput, GetUserOperation>>,
    complete: CompleteGetUser,
}

impl GetUserFlow {
    fn new(operation: GetUserOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetUser;
        let config = QueryStepConfig::new(
            "GetUser",
            StepAnnotations::new(
                "get-user",
                "GetUser",
                "Read a public X profile by username.",
            ),
            operation,
            ConnectionRef::new("x-twitter", CONNECTION_NAME),
            |input: &GetUserInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_user_step(config)?);
        Ok(Self {
            start: PrepareGetUser {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetUserFlow {
    type StartInput = GetUserRequest;

    fn flow_type(&self) -> &'static str {
        "RustXGetUser"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetUserInput, GetUserOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetUserFlow::new(client.get_user())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getUser")?;
    let client = fixture.client()?;
    let result: UserMetadata = support::read_once(
        || GetUserFlow::new(client.get_user()),
        GetUserRequest {
            username: "ada".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
