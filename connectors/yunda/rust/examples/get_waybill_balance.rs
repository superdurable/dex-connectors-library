// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_yunda::{
    Client, GetWaybillBalanceInput, GetWaybillBalanceOperation, GetWaybillBalanceOutput,
    new_get_waybill_balance_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "yunda";

/// The connection identifies the Baima account.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetWaybillBalanceRequest {}

// dex:group group-id:balance group-label:"GetWaybillBalance"
// dex:explanation text:"Complete the Flow with the selected Yunda result."
struct CompleteGetWaybillBalance;

impl Step for CompleteGetWaybillBalance {
    type Input = QueryResult<Option<GetWaybillBalanceOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:yunda group-label:"Yunda"
// dex:explanation text:"Read the waybill balance for the Baima account."
struct PrepareGetWaybillBalance {
    query: Arc<QueryStep<GetWaybillBalanceInput, GetWaybillBalanceOperation>>,
}
impl Step for PrepareGetWaybillBalance {
    type Input = GetWaybillBalanceRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let request = GetWaybillBalanceInput {};
        Ok(StepDecision::go_to::<
            QueryStep<GetWaybillBalanceInput, GetWaybillBalanceOperation>,
        >(&self.query, request))
    }
}

struct GetWaybillBalanceFlow {
    start: PrepareGetWaybillBalance,
    query: Arc<QueryStep<GetWaybillBalanceInput, GetWaybillBalanceOperation>>,
    complete: CompleteGetWaybillBalance,
}

impl GetWaybillBalanceFlow {
    fn new(operation: GetWaybillBalanceOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetWaybillBalance;
        let config = QueryStepConfig::new(
            "GetWaybillBalance",
            StepAnnotations::new(
                "balance",
                "GetWaybillBalance",
                "Read the authorized Baima waybill balance.",
            ),
            operation,
            ConnectionRef::new("yunda", CONNECTION_NAME),
            |input: &GetWaybillBalanceInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_waybill_balance_step(config)?);
        Ok(Self {
            start: PrepareGetWaybillBalance {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetWaybillBalanceFlow {
    type StartInput = GetWaybillBalanceRequest;

    fn flow_type(&self) -> &'static str {
        "RustYundaGetWaybillBalance"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetWaybillBalanceInput, GetWaybillBalanceOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetWaybillBalanceFlow::new(client.get_waybill_balance())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "getWaybillBalance-found",
    ));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: GetWaybillBalanceOutput = support::read_once(
            || GetWaybillBalanceFlow::new(client.get_waybill_balance()),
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
                &ConnectionKey::new("yunda", "yunda"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"appKey":"999999","partnerID":"REDACTED_PARTNER_ID","appSecret":"rotated-key","baimaSecret":"REDACTED_BAIMA_SECRET"}),
                    )?,
                    expires_at: None,
                    auth_method: "api_key".into(),
                },
            )?;
        }
    }
    Ok(())
}
