// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_oppo::{
    Client, GetPushQuotaInput, GetPushQuotaOperation, GetPushQuotaOutput, new_get_push_quota_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "oppo";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct QuotaRequest {}

// dex:group group-id:oppo group-label:"Oppo"
// dex:explanation text:"Complete the Flow with the selected Oppo result."
struct CompleteGetPushQuota;

impl Step for CompleteGetPushQuota {
    type Input = QueryResult<Option<GetPushQuotaOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:oppo group-label:"Oppo"
// dex:explanation text:"Map the caller's selection to the Oppo query."
struct PrepareGetPushQuota {
    query: Arc<QueryStep<GetPushQuotaInput, GetPushQuotaOperation>>,
}
impl Step for PrepareGetPushQuota {
    type Input = QuotaRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetPushQuotaInput {};
        Ok(StepDecision::go_to::<
            QueryStep<GetPushQuotaInput, GetPushQuotaOperation>,
        >(&self.query, filters))
    }
}

struct GetPushQuotaFlow {
    start: PrepareGetPushQuota,
    query: Arc<QueryStep<GetPushQuotaInput, GetPushQuotaOperation>>,
    complete: CompleteGetPushQuota,
}

impl GetPushQuotaFlow {
    fn new(operation: GetPushQuotaOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetPushQuota;
        let config = QueryStepConfig::new(
            "GetPushQuota",
            StepAnnotations::new("oppo", "GetPushQuota", "Read the daily push quota."),
            operation,
            ConnectionRef::new("oppo", CONNECTION_NAME),
            |input: &GetPushQuotaInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_push_quota_step(config)?);
        Ok(Self {
            start: PrepareGetPushQuota {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetPushQuotaFlow {
    type StartInput = QuotaRequest;

    fn flow_type(&self) -> &'static str {
        "RustOppoGetPushQuota"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetPushQuotaInput, GetPushQuotaOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetPushQuotaFlow::new(client.get_push_quota())?)
}

#[test]
fn retries_and_returns_get_push_quota() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: GetPushQuotaOutput = support::read_once(
        || GetPushQuotaFlow::new(client.get_push_quota()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 4);
    Ok(())
}
