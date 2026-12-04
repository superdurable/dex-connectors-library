// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_onenet::{
    Client, DeviceDetail, QueryDeviceDetailInput, QueryDeviceDetailOperation,
    new_query_device_detail_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "onenet";

/// Selection entered when starting this Flow in Dex Web.
// dex:group group-id:devices group-label:"QueryDeviceDetail"
// dex:explanation text:"Complete the Flow with the selected OneNet result."
struct CompleteQueryDeviceDetail;

impl Step for CompleteQueryDeviceDetail {
    type Input = QueryResult<Option<DeviceDetail>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:onenet group-label:"OneNet"
// dex:explanation text:"Map the caller's selection to the OneNet query."
struct PrepareQueryDeviceDetail {
    query: Arc<QueryStep<QueryDeviceDetailInput, QueryDeviceDetailOperation>>,
}
impl Step for PrepareQueryDeviceDetail {
    type Input = QueryDeviceDetailInput;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<QueryDeviceDetailInput, QueryDeviceDetailOperation>,
        >(&self.query, input))
    }
}

struct QueryDeviceDetailFlow {
    start: PrepareQueryDeviceDetail,
    query: Arc<QueryStep<QueryDeviceDetailInput, QueryDeviceDetailOperation>>,
    complete: CompleteQueryDeviceDetail,
}

impl QueryDeviceDetailFlow {
    fn new(operation: QueryDeviceDetailOperation) -> Result<Self, ValidationError> {
        let complete = CompleteQueryDeviceDetail;
        let config = QueryStepConfig::new(
            "QueryDeviceDetail",
            StepAnnotations::new(
                "devices",
                "QueryDeviceDetail",
                "Read the named device in the configured OneNET product.",
            ),
            operation,
            ConnectionRef::new("onenet", CONNECTION_NAME),
            |input: &QueryDeviceDetailInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_query_device_detail_step(config)?);
        Ok(Self {
            start: PrepareQueryDeviceDetail {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for QueryDeviceDetailFlow {
    type StartInput = QueryDeviceDetailInput;

    fn flow_type(&self) -> &'static str {
        "RustOneNetQueryDeviceDetail"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<QueryDeviceDetailInput, QueryDeviceDetailOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(QueryDeviceDetailFlow::new(client.query_device_detail())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "queryDeviceDetail-found",
    ));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: DeviceDetail = support::read_once(
            || QueryDeviceDetailFlow::new(client.query_device_detail()),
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
                &ConnectionKey::new("onenet", "onenet"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"userId":"130038","accessKey":"cm90YXRlZC1rZXk=","productId":"demo123"}),
                    )?,
                    expires_at: None,
                    auth_method: "api_key".into(),
                },
            )?;
        }
    }
    Ok(())
}
