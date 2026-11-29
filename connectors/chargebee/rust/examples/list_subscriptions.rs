// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_chargebee::{
    Client, ListSubscriptionsInput, ListSubscriptionsOperation, SubscriptionPage,
    new_list_subscriptions_step,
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
// dex:explanation text:"Return the listSubscriptions result."
struct ReturnSubscriptionPage;

impl Step for ReturnSubscriptionPage {
    type Input = QueryResult<Option<SubscriptionPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListSubscriptionsFlow {
    query: QueryStep<ListSubscriptionsInput, ListSubscriptionsOperation>,
    complete: ReturnSubscriptionPage,
}

impl ListSubscriptionsFlow {
    fn new(operation: ListSubscriptionsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSubscriptionPage;
        let config = QueryStepConfig::new(
            "ListSubscriptions",
            StepAnnotations::new(
                "chargebee",
                "Chargebee",
                "List a page of subscription metadata.",
            ),
            operation,
            ConnectionRef::new("chargebee", CONNECTION_NAME),
            |input: &ListSubscriptionsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_subscriptions_step(config)?,
            complete,
        })
    }
}

impl Flow for ListSubscriptionsFlow {
    type StartInput = ListSubscriptionsInput;

    fn flow_type(&self) -> &'static str {
        "RustChargebeeListSubscriptions"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListSubscriptionsFlow::new(client.list_subscriptions())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("listSubscriptions")?;
    let client = fixture.client()?;
    let result: SubscriptionPage = support::read_once(
        || ListSubscriptionsFlow::new(client.list_subscriptions()),
        serde_json::from_value(fixture.input.clone())?,
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
