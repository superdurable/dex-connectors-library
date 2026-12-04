// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_kingsoftcloud::{
    Client, ListUsersInput, ListUsersOperation, ListUsersOutput, new_list_users_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "kingsoftcloud";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListUsersRequest {
    #[serde(default)]
    marker: String,
    #[serde(default)]
    max_items: i64,
}

// dex:group group-id:users group-label:"ListUsers"
// dex:explanation text:"Complete the Flow with the selected KingsoftCloud result."
struct CompleteListUsers;

impl Step for CompleteListUsers {
    type Input = QueryResult<Option<ListUsersOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:kingsoftcloud group-label:"KingsoftCloud"
// dex:explanation text:"Map the caller's selection to the KingsoftCloud query."
struct PrepareListUsers {
    query: Arc<QueryStep<ListUsersInput, ListUsersOperation>>,
}
impl Step for PrepareListUsers {
    type Input = ListUsersRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListUsersInput {
            marker: input.marker,
            max_items: input.max_items,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListUsersInput, ListUsersOperation>,
        >(&self.query, filters))
    }
}

struct ListUsersFlow {
    start: PrepareListUsers,
    query: Arc<QueryStep<ListUsersInput, ListUsersOperation>>,
    complete: CompleteListUsers,
}

impl ListUsersFlow {
    fn new(operation: ListUsersOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListUsers;
        let config = QueryStepConfig::new(
            "ListUsers",
            StepAnnotations::new(
                "users",
                "ListUsers",
                "List one page of KingsoftCloud IAM user identities.",
            ),
            operation,
            ConnectionRef::new("kingsoftcloud", CONNECTION_NAME),
            |input: &ListUsersInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_users_step(config)?);
        Ok(Self {
            start: PrepareListUsers {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListUsersFlow {
    type StartInput = ListUsersRequest;

    fn flow_type(&self) -> &'static str {
        "RustKingsoftCloudListUsers"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListUsersInput, ListUsersOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListUsersFlow::new(client.list_users())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new("listUsers-listed"));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: ListUsersOutput = support::read_once(
            || ListUsersFlow::new(client.list_users()),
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
                &ConnectionKey::new("kingsoftcloud", "kingsoftcloud"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"access_key_id":"test-access-key-id","secret_access_key":"rotated-key"}),
                    )?,
                    expires_at: None,
                    auth_method: "api_key".into(),
                },
            )?;
        }
    }
    Ok(())
}
