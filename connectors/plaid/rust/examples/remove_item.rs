// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_plaid::{
    Client, ItemRemoval, RemoveItemInput, RemoveItemOperation, new_remove_item_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "plaid";

/// Start input for the application bound to the connection.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct RemoveItemRequest {}

// dex:group group-id:plaid group-label:"Plaid"
// dex:explanation text:"Complete the Flow with the selected Plaid result."
struct CompleteRemoveItem;

impl Step for CompleteRemoveItem {
    type Input = MutationResult<Option<ItemRemoval>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:plaid group-label:"Plaid"
// dex:explanation text:"Disconnect the linked Item and invalidate its access token."
struct PrepareRemoveItem {
    removal: Arc<MutationStep<RemoveItemInput, RemoveItemOperation>>,
}
impl Step for PrepareRemoveItem {
    type Input = RemoveItemRequest;
    fn execute(&self, _: &mut Context, _: Self::Input) -> HandlerResult<StepDecision> {
        let input = RemoveItemInput {};
        Ok(StepDecision::go_to::<
            MutationStep<RemoveItemInput, RemoveItemOperation>,
        >(&self.removal, input))
    }
}

struct RemoveItemFlow {
    start: PrepareRemoveItem,
    removal: Arc<MutationStep<RemoveItemInput, RemoveItemOperation>>,
    complete: CompleteRemoveItem,
}

impl RemoveItemFlow {
    fn new(operation: RemoveItemOperation) -> Result<Self, ValidationError> {
        let complete = CompleteRemoveItem;
        let config = MutationStepConfig::new(
            "RemoveItem",
            StepAnnotations::new(
                "plaid",
                "RemoveItem",
                "Disconnect the linked Item and invalidate its access token.",
            ),
            operation,
            ConnectionRef::new("plaid", CONNECTION_NAME),
            |input: &RemoveItemInput| input.clone(),
            BTreeMap::from([("removed".to_owned(), BranchTarget::to(&complete))]),
        );
        let removal = Arc::new(new_remove_item_step(config)?);
        Ok(Self {
            start: PrepareRemoveItem {
                removal: removal.clone(),
            },
            removal,
            complete,
        })
    }
}

impl Flow for RemoveItemFlow {
    type StartInput = RemoveItemRequest;

    fn flow_type(&self) -> &'static str {
        "RustPlaidRemoveItem"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<RemoveItemInput, RemoveItemOperation>>(&self.removal)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(RemoveItemFlow::new(client.remove_item())?)
}

#[test]
fn retries_and_returns_remove_item() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("removeItem-alreadyAbsent")?;
    let client = provider.client()?;
    let result: ItemRemoval = support::read_once(
        || RemoveItemFlow::new(client.remove_item()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
