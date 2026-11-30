// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_useasy::{
    Client, ListAgentsInput, ListAgentsOperation, ListAgentsOutput, new_list_agents_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "useasy";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListAgentsRequest {
    #[serde(default)]
    page: i64,
    #[serde(default)]
    page_size: i64,
}

// dex:group group-id:agents group-label:"ListAgents"
// dex:explanation text:"Complete the Flow with the selected Useasy result."
struct CompleteListAgents;

impl Step for CompleteListAgents {
    type Input = QueryResult<Option<ListAgentsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:useasy group-label:"Useasy"
// dex:explanation text:"Map the caller's selection to the Useasy query."
struct PrepareListAgents {
    query: Arc<QueryStep<ListAgentsInput, ListAgentsOperation>>,
}
impl Step for PrepareListAgents {
    type Input = ListAgentsRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListAgentsInput {
            page: input.page,
            page_size: input.page_size,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListAgentsInput, ListAgentsOperation>,
        >(&self.query, filters))
    }
}

struct ListAgentsFlow {
    start: PrepareListAgents,
    query: Arc<QueryStep<ListAgentsInput, ListAgentsOperation>>,
    complete: CompleteListAgents,
}

impl ListAgentsFlow {
    fn new(operation: ListAgentsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListAgents;
        let config = QueryStepConfig::new(
            "ListAgents",
            StepAnnotations::new(
                "agents",
                "ListAgents",
                "List one page of Useasy agent metadata.",
            ),
            operation,
            ConnectionRef::new("useasy", CONNECTION_NAME),
            |input: &ListAgentsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_agents_step(config)?);
        Ok(Self {
            start: PrepareListAgents {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListAgentsFlow {
    type StartInput = ListAgentsRequest;

    fn flow_type(&self) -> &'static str {
        "RustUseasyListAgents"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListAgentsInput, ListAgentsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListAgentsFlow::new(client.list_agents())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new("listAgents-listed"));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: ListAgentsOutput = support::read_once(
            || ListAgentsFlow::new(client.list_agents()),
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
                &ConnectionKey::new("useasy", "useasy"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"app_id":"1011","secret_key":"rotated-key"}),
                    )?,
                    expires_at: None,
                    auth_method: "api_key".into(),
                },
            )?;
        }
    }
    Ok(())
}
