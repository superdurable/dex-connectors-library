// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_submail::{
    Client, GetSMSBalanceInput, GetSMSBalanceOperation, SMSBalance, new_get_sms_balance_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "submail";

// dex:group group-id:balance group-label:"Balance"
// dex:explanation text:"Return the SMS credit balances."
struct ReturnBalance;

impl Step for ReturnBalance {
    type Input = QueryResult<Option<SMSBalance>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetSMSBalanceFlow {
    query: QueryStep<GetSMSBalanceInput, GetSMSBalanceOperation>,
    complete: ReturnBalance,
}

impl GetSMSBalanceFlow {
    fn new(operation: GetSMSBalanceOperation) -> Result<Self, ValidationError> {
        let complete = ReturnBalance;
        let config = QueryStepConfig::new(
            "GetSMSBalance",
            StepAnnotations::new("balance", "Balance", "Read the SMS credit balances."),
            operation,
            ConnectionRef::new("submail", CONNECTION_NAME),
            |input: &GetSMSBalanceInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_sms_balance_step(config)?,
            complete,
        })
    }
}

impl Flow for GetSMSBalanceFlow {
    type StartInput = GetSMSBalanceInput;

    fn flow_type(&self) -> &'static str {
        "RustSubmailGetSMSBalance"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetSMSBalanceFlow::new(client.get_sms_balance())?)
}

#[test]
fn retries_and_returns_only_metadata() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: SMSBalance = support::read_once(
        || GetSMSBalanceFlow::new(client.get_sms_balance()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
