// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_xiaoetech::{
    Client, ListRootGoodsCategoriesInput, ListRootGoodsCategoriesOperation,
    ListRootGoodsCategoriesOutput, new_list_root_goods_categories_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "xiaoetech";

/// The connection identifies the authorized store.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListRootGoodsCategoriesRequest {}

// dex:group group-id:store group-label:"ListRootGoodsCategories"
// dex:explanation text:"Complete the Flow with the selected XiaoeTech result."
struct CompleteListRootGoodsCategories;

impl Step for CompleteListRootGoodsCategories {
    type Input = QueryResult<Option<ListRootGoodsCategoriesOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:xiaoetech group-label:"XiaoeTech"
// dex:explanation text:"List root goods categories for the authorized store."
struct PrepareListRootGoodsCategories {
    query: Arc<QueryStep<ListRootGoodsCategoriesInput, ListRootGoodsCategoriesOperation>>,
}
impl Step for PrepareListRootGoodsCategories {
    type Input = ListRootGoodsCategoriesRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let request = ListRootGoodsCategoriesInput {};
        Ok(StepDecision::go_to::<
            QueryStep<ListRootGoodsCategoriesInput, ListRootGoodsCategoriesOperation>,
        >(&self.query, request))
    }
}

struct ListRootGoodsCategoriesFlow {
    start: PrepareListRootGoodsCategories,
    query: Arc<QueryStep<ListRootGoodsCategoriesInput, ListRootGoodsCategoriesOperation>>,
    complete: CompleteListRootGoodsCategories,
}

impl ListRootGoodsCategoriesFlow {
    fn new(operation: ListRootGoodsCategoriesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListRootGoodsCategories;
        let config = QueryStepConfig::new(
            "ListRootGoodsCategories",
            StepAnnotations::new(
                "store",
                "ListRootGoodsCategories",
                "List the store’s root goods categories.",
            ),
            operation,
            ConnectionRef::new("xiaoetech", CONNECTION_NAME),
            |input: &ListRootGoodsCategoriesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_root_goods_categories_step(config)?);
        Ok(Self {
            start: PrepareListRootGoodsCategories {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListRootGoodsCategoriesFlow {
    type StartInput = ListRootGoodsCategoriesRequest;

    fn flow_type(&self) -> &'static str {
        "RustXiaoeTechListRootGoodsCategories"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListRootGoodsCategoriesInput, ListRootGoodsCategoriesOperation>>(
                &self.query,
            )
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListRootGoodsCategoriesFlow::new(
        client.list_root_goods_categories(),
    )?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "listRootGoodsCategories-listed",
    ));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: ListRootGoodsCategoriesOutput = support::read_once(
            || ListRootGoodsCategoriesFlow::new(client.list_root_goods_categories()),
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
                &ConnectionKey::new("xiaoetech", "xiaoetech"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"client_id":"xop-test","secret_key":"rotated-key","app_id":"app-test"}),
                    )?,
                    expires_at: None,
                    auth_method: "api_key".into(),
                },
            )?;
        }
    }
    Ok(())
}
