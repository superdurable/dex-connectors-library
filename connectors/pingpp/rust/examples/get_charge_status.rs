// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_pingpp::{
    Client, GetChargeStatusInput, GetChargeStatusOperation, GetChargeStatusOutput,
    new_get_charge_status_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "pingpp";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ChargeStatusRequest {
    charge_id: String,
}

// dex:group group-id:get-charge-status group-label:"GetChargeStatus"
// dex:explanation text:"Complete the Flow with the selected Ping++ result."
struct CompleteGetChargeStatus;

impl Step for CompleteGetChargeStatus {
    type Input = QueryResult<Option<GetChargeStatusOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:pingpp group-label:"Ping++"
// dex:explanation text:"Map the caller's selection to the Ping++ query."
struct PrepareGetChargeStatus {
    query: Arc<QueryStep<GetChargeStatusInput, GetChargeStatusOperation>>,
}
impl Step for PrepareGetChargeStatus {
    type Input = ChargeStatusRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetChargeStatusInput {
            charge_id: request.charge_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetChargeStatusInput, GetChargeStatusOperation>,
        >(&self.query, filters))
    }
}

struct GetChargeStatusFlow {
    start: PrepareGetChargeStatus,
    query: Arc<QueryStep<GetChargeStatusInput, GetChargeStatusOperation>>,
    complete: CompleteGetChargeStatus,
}

impl GetChargeStatusFlow {
    fn new(operation: GetChargeStatusOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetChargeStatus;
        let config = QueryStepConfig::new(
            "GetChargeStatus",
            StepAnnotations::new(
                "get-charge-status",
                "GetChargeStatus",
                "Read the payment status of a single charge.",
            ),
            operation,
            ConnectionRef::new("pingpp", CONNECTION_NAME),
            |input: &GetChargeStatusInput| input.clone(),
            BTreeMap::from([("fetched".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_charge_status_step(config)?);
        Ok(Self {
            start: PrepareGetChargeStatus {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetChargeStatusFlow {
    type StartInput = ChargeStatusRequest;

    fn flow_type(&self) -> &'static str {
        "RustPingPPGetChargeStatus"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetChargeStatusInput, GetChargeStatusOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetChargeStatusFlow::new(client.get_charge_status())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getChargeStatus")?;
    let client = fixture.client()?;
    let result: GetChargeStatusOutput = support::read_once(
        || GetChargeStatusFlow::new(client.get_charge_status()),
        ChargeStatusRequest {
            charge_id: "ch_sample123".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
