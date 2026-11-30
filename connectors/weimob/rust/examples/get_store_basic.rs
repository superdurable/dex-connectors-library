// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_weimob::{
    Client, GetStoreBasicInput, GetStoreBasicOperation, StoreBasic, new_get_store_basic_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "weimob";

/// The connection identifies the authorized store.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetStoreBasicRequest {}

// dex:group group-id:store group-label:"GetStoreBasic"
// dex:explanation text:"Complete the Flow with the selected Weimob result."
struct CompleteGetStoreBasic;

impl Step for CompleteGetStoreBasic {
    type Input = QueryResult<Option<StoreBasic>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:weimob group-label:"Weimob"
// dex:explanation text:"Start the profile query for the authorized store."
struct PrepareGetStoreBasic {
    query: Arc<QueryStep<GetStoreBasicInput, GetStoreBasicOperation>>,
}
impl Step for PrepareGetStoreBasic {
    type Input = GetStoreBasicRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let request = GetStoreBasicInput {};
        Ok(StepDecision::go_to::<
            QueryStep<GetStoreBasicInput, GetStoreBasicOperation>,
        >(&self.query, request))
    }
}

struct GetStoreBasicFlow {
    start: PrepareGetStoreBasic,
    query: Arc<QueryStep<GetStoreBasicInput, GetStoreBasicOperation>>,
    complete: CompleteGetStoreBasic,
}

impl GetStoreBasicFlow {
    fn new(operation: GetStoreBasicOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetStoreBasic;
        let config = QueryStepConfig::new(
            "GetStoreBasic",
            StepAnnotations::new(
                "store",
                "GetStoreBasic",
                "Read the authorized WOS store profile.",
            ),
            operation,
            ConnectionRef::new("weimob", CONNECTION_NAME),
            |input: &GetStoreBasicInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_store_basic_step(config)?);
        Ok(Self {
            start: PrepareGetStoreBasic {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetStoreBasicFlow {
    type StartInput = GetStoreBasicRequest;

    fn flow_type(&self) -> &'static str {
        "RustWeimobGetStoreBasic"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetStoreBasicInput, GetStoreBasicOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetStoreBasicFlow::new(client.get_store_basic())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "getStoreBasic-found",
    ));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: StoreBasic = support::read_once(
            || GetStoreBasicFlow::new(client.get_store_basic()),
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
                &ConnectionKey::new("weimob", "weimob"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"clientID":"example-client-id","clientSecret":"rotated-key","shopID":"400019"}),
                    )?,
                    expires_at: None,
                    auth_method: "api_key".into(),
                },
            )?;
        }
    }
    Ok(())
}
