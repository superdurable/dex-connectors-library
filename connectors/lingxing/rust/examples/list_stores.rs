// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_lingxing::{
    Client, ListStoresInput, ListStoresOperation, StoreList, new_list_stores_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "lingxing";

/// Selection entered when starting this Flow in Dex Web.
// dex:group group-id:stores group-label:"ListStores"
// dex:explanation text:"Complete the Flow with the selected Lingxing result."
struct CompleteListStores;

impl Step for CompleteListStores {
    type Input = QueryResult<Option<StoreList>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:lingxing group-label:"Lingxing"
// dex:explanation text:"Map the caller's selection to the Lingxing query."
struct PrepareListStores {
    query: Arc<QueryStep<ListStoresInput, ListStoresOperation>>,
}
impl Step for PrepareListStores {
    type Input = ListStoresInput;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<ListStoresInput, ListStoresOperation>,
        >(&self.query, input))
    }
}

struct ListStoresFlow {
    start: PrepareListStores,
    query: Arc<QueryStep<ListStoresInput, ListStoresOperation>>,
    complete: CompleteListStores,
}

impl ListStoresFlow {
    fn new(operation: ListStoresOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListStores;
        let config = QueryStepConfig::new(
            "ListStores",
            StepAnnotations::new(
                "users",
                "ListStores",
                "List one page of Lingxing authorized store identities.",
            ),
            operation,
            ConnectionRef::new("lingxing", CONNECTION_NAME),
            |input: &ListStoresInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_stores_step(config)?);
        Ok(Self {
            start: PrepareListStores {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListStoresFlow {
    type StartInput = ListStoresInput;

    fn flow_type(&self) -> &'static str {
        "RustLingxingListStores"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListStoresInput, ListStoresOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListStoresFlow::new(client.list_stores())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new("listStores-listed"));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: StoreList = support::read_once(
            || ListStoresFlow::new(client.list_stores()),
            serde_json::from_value(fixture.scenario["input"].clone())?,
        )?;
        assert_eq!(
            serde_json::to_value(result)?,
            fixture.scenario["expected"]["output"]
        );
        assert_eq!(
            fixture.calls.load(std::sync::atomic::Ordering::SeqCst),
            run * 2 + 1
        );
        if run == 1 {
            use dex_connectors_sdk::projectconfig::{ConnectionKey, CredentialMaterial};
            connections.replace_credential(
                &ConnectionKey::new("lingxing", "lingxing"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"app_id":"REDACTED-APP-ID1","app_secret":"rotated-key"}),
                    )?,
                    expires_at: None,
                    auth_method: "api_key".into(),
                },
            )?;
        }
    }
    Ok(())
}
