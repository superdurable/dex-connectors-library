// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_chargebee::{
    Client, GetSubscriptionInput, GetSubscriptionOperation, SubscriptionStatus,
    new_get_subscription_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "chargebee";

// dex:group group-id:chargebee group-label:"Chargebee"
// dex:explanation text:"Return the getSubscription result."
struct ReturnSubscriptionStatus;

impl Step for ReturnSubscriptionStatus {
    type Input = QueryResult<Option<SubscriptionStatus>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetSubscriptionFlow {
    query: QueryStep<GetSubscriptionInput, GetSubscriptionOperation>,
    complete: ReturnSubscriptionStatus,
}

impl GetSubscriptionFlow {
    fn new(operation: GetSubscriptionOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSubscriptionStatus;
        let config = QueryStepConfig::new(
            "GetSubscription",
            StepAnnotations::new(
                "chargebee",
                "Chargebee",
                "Read one subscription by its Chargebee ID.",
            ),
            operation,
            ConnectionRef::new("chargebee", CONNECTION_NAME),
            |input: &GetSubscriptionInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_subscription_step(config)?,
            complete,
        })
    }
}

impl Flow for GetSubscriptionFlow {
    type StartInput = GetSubscriptionInput;

    fn flow_type(&self) -> &'static str {
        "RustChargebeeGetSubscription"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetSubscriptionFlow::new(client.get_subscription())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getSubscription")?;
    let client = fixture.client()?;
    let result: SubscriptionStatus = support::read_once(
        || GetSubscriptionFlow::new(client.get_subscription()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
