// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_tuya::{
    Client, DeviceDetail, GetDeviceDetailsInput, GetDeviceDetailsOperation,
    new_get_device_details_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "tuya";

/// Selection entered when starting this Flow in Dex Web.
// dex:group group-id:devices group-label:"GetDeviceDetails"
// dex:explanation text:"Complete the Flow with the selected Tuya result."
struct CompleteGetDeviceDetails;

impl Step for CompleteGetDeviceDetails {
    type Input = QueryResult<Option<DeviceDetail>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:tuya group-label:"Tuya"
// dex:explanation text:"Map the caller's selection to the Tuya query."
struct PrepareGetDeviceDetails {
    query: Arc<QueryStep<GetDeviceDetailsInput, GetDeviceDetailsOperation>>,
}
impl Step for PrepareGetDeviceDetails {
    type Input = GetDeviceDetailsInput;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetDeviceDetailsInput, GetDeviceDetailsOperation>,
        >(&self.query, input))
    }
}

struct GetDeviceDetailsFlow {
    start: PrepareGetDeviceDetails,
    query: Arc<QueryStep<GetDeviceDetailsInput, GetDeviceDetailsOperation>>,
    complete: CompleteGetDeviceDetails,
}

impl GetDeviceDetailsFlow {
    fn new(operation: GetDeviceDetailsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetDeviceDetails;
        let config = QueryStepConfig::new(
            "GetDeviceDetails",
            StepAnnotations::new(
                "devices",
                "GetDeviceDetails",
                "Read the linked device by its ID.",
            ),
            operation,
            ConnectionRef::new("tuya", CONNECTION_NAME),
            |input: &GetDeviceDetailsInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_device_details_step(config)?);
        Ok(Self {
            start: PrepareGetDeviceDetails {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetDeviceDetailsFlow {
    type StartInput = GetDeviceDetailsInput;

    fn flow_type(&self) -> &'static str {
        "RustTuyaGetDeviceDetails"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetDeviceDetailsInput, GetDeviceDetailsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetDeviceDetailsFlow::new(client.get_device_details())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "getDeviceDetails-found",
    ));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: DeviceDetail = support::read_once(
            || GetDeviceDetailsFlow::new(client.get_device_details()),
            serde_json::from_value(fixture.scenario["input"].clone())?,
        )?;
        assert_eq!(
            serde_json::to_value(result)?,
            fixture.scenario["expected"]["output"]
        );
        assert_eq!(
            fixture.calls.load(std::sync::atomic::Ordering::SeqCst),
            run * 2 + 2
        );
        if run == 1 {
            use dex_connectors_sdk::projectconfig::{ConnectionKey, CredentialMaterial};
            connections.replace_credential(
                &ConnectionKey::new("tuya", "tuya"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"client_id":"rotated-id","client_secret":"rotated-secret"}),
                    )?,
                    expires_at: None,
                    auth_method: "api_key".into(),
                },
            )?;
        }
    }
    Ok(())
}
