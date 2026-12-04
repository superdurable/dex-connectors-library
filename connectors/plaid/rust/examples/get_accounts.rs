// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_plaid::{
    AccountsSnapshot, Client, GetAccountsInput, GetAccountsOperation, new_get_accounts_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "plaid";

/// Start input for the application bound to the connection.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetAccountsRequest {
    item_id: String,
}

// dex:group group-id:plaid group-label:"Plaid"
// dex:explanation text:"Complete the Flow with the selected Plaid result."
struct CompleteGetAccounts;

impl Step for CompleteGetAccounts {
    type Input = QueryResult<Option<AccountsSnapshot>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:plaid group-label:"Plaid"
// dex:explanation text:"Read the account IDs, types and subtypes for the linked Item."
struct PrepareGetAccounts {
    query: Arc<QueryStep<GetAccountsInput, GetAccountsOperation>>,
}
impl Step for PrepareGetAccounts {
    type Input = GetAccountsRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let input = GetAccountsInput {
            item_id: request.item_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetAccountsInput, GetAccountsOperation>,
        >(&self.query, input))
    }
}

struct GetAccountsFlow {
    start: PrepareGetAccounts,
    query: Arc<QueryStep<GetAccountsInput, GetAccountsOperation>>,
    complete: CompleteGetAccounts,
}

impl GetAccountsFlow {
    fn new(operation: GetAccountsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetAccounts;
        let config = QueryStepConfig::new(
            "GetAccounts",
            StepAnnotations::new(
                "plaid",
                "GetAccounts",
                "Read the account IDs, types and subtypes for the linked Item.",
            ),
            operation,
            ConnectionRef::new("plaid", CONNECTION_NAME),
            |input: &GetAccountsInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_accounts_step(config)?);
        Ok(Self {
            start: PrepareGetAccounts {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetAccountsFlow {
    type StartInput = GetAccountsRequest;

    fn flow_type(&self) -> &'static str {
        "RustPlaidGetAccounts"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetAccountsInput, GetAccountsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetAccountsFlow::new(client.get_accounts())?)
}

#[test]
fn retries_and_returns_get_accounts() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getAccounts-found")?;
    let client = provider.client()?;
    let result: AccountsSnapshot = support::read_once(
        || GetAccountsFlow::new(client.get_accounts()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
