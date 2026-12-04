// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_qiniu::{
    Client, ListBucketsInput, ListBucketsOperation, ListBucketsOutput, new_list_buckets_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "qiniu";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct BucketListRequest {}

// dex:group group-id:qiniu group-label:"Qiniu"
// dex:explanation text:"Complete the Flow with the selected Qiniu result."
struct CompleteListBuckets;

impl Step for CompleteListBuckets {
    type Input = QueryResult<Option<ListBucketsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:qiniu group-label:"Qiniu"
// dex:explanation text:"Map the caller's selection to the Qiniu query."
struct PrepareListBuckets {
    query: Arc<QueryStep<ListBucketsInput, ListBucketsOperation>>,
}
impl Step for PrepareListBuckets {
    type Input = BucketListRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListBucketsInput {};
        Ok(StepDecision::go_to::<
            QueryStep<ListBucketsInput, ListBucketsOperation>,
        >(&self.query, filters))
    }
}

struct ListBucketsFlow {
    start: PrepareListBuckets,
    query: Arc<QueryStep<ListBucketsInput, ListBucketsOperation>>,
    complete: CompleteListBuckets,
}

impl ListBucketsFlow {
    fn new(operation: ListBucketsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListBuckets;
        let config = QueryStepConfig::new(
            "ListBuckets",
            StepAnnotations::new("qiniu", "ListBuckets", "Read the bucket list."),
            operation,
            ConnectionRef::new("qiniu", CONNECTION_NAME),
            |input: &ListBucketsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_buckets_step(config)?);
        Ok(Self {
            start: PrepareListBuckets {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListBucketsFlow {
    type StartInput = BucketListRequest;

    fn flow_type(&self) -> &'static str {
        "RustQiniuListBuckets"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListBucketsInput, ListBucketsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListBucketsFlow::new(client.list_buckets())?)
}

#[test]
fn retries_and_returns_list_buckets() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new()?);
    let client = provider.client()?;
    let result: ListBucketsOutput = support::read_once(
        || ListBucketsFlow::new(client.list_buckets()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
