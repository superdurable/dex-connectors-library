// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_qiyuesuo::{
    Client, ListContractsInput, ListContractsOperation, ListContractsOutput,
    new_list_contracts_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "qiyuesuo";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListContractsRequest {
    #[serde(default)]
    offset: i64,
    #[serde(default)]
    limit: i64,
}

// dex:group group-id:contracts group-label:"ListContracts"
// dex:explanation text:"Complete the Flow with the selected Qiyuesuo result."
struct CompleteListContracts;

impl Step for CompleteListContracts {
    type Input = QueryResult<Option<ListContractsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:qiyuesuo group-label:"Qiyuesuo"
// dex:explanation text:"Map the caller's selection to the Qiyuesuo query."
struct PrepareListContracts {
    query: Arc<QueryStep<ListContractsInput, ListContractsOperation>>,
}
impl Step for PrepareListContracts {
    type Input = ListContractsRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListContractsInput {
            offset: input.offset,
            limit: input.limit,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListContractsInput, ListContractsOperation>,
        >(&self.query, filters))
    }
}

struct ListContractsFlow {
    start: PrepareListContracts,
    query: Arc<QueryStep<ListContractsInput, ListContractsOperation>>,
    complete: CompleteListContracts,
}

impl ListContractsFlow {
    fn new(operation: ListContractsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListContracts;
        let config = QueryStepConfig::new(
            "ListContracts",
            StepAnnotations::new(
                "contracts",
                "ListContracts",
                "List one page of Qiyuesuo contract statuses.",
            ),
            operation,
            ConnectionRef::new("qiyuesuo", CONNECTION_NAME),
            |input: &ListContractsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_contracts_step(config)?);
        Ok(Self {
            start: PrepareListContracts {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListContractsFlow {
    type StartInput = ListContractsRequest;

    fn flow_type(&self) -> &'static str {
        "RustQiyuesuoListContracts"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListContractsInput, ListContractsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListContractsFlow::new(client.list_contracts())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "listContracts-listed",
    ));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: ListContractsOutput = support::read_once(
            || ListContractsFlow::new(client.list_contracts()),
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
                &ConnectionKey::new("qiyuesuo", "qiyuesuo"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"app_token":"app-token","app_secret":"rotated-key"}),
                    )?,
                    expires_at: None,
                    auth_method: "api_key".into(),
                },
            )?;
        }
    }
    Ok(())
}
