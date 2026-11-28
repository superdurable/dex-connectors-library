// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_meta_instagram_business::{
    Client, GetAccountInput, GetAccountOperation, InstagramAccount, new_get_account_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "instagram-business";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetAccountRequest {
    ig_user_id: String,
}

// dex:group group-id:get-account group-label:"GetAccount"
// dex:explanation text:"Complete the Flow with the selected InstagramBusiness result."
struct CompleteGetAccount;

impl Step for CompleteGetAccount {
    type Input = QueryResult<Option<InstagramAccount>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:instagram-business group-label:"InstagramBusiness"
// dex:explanation text:"Map the caller's selection to the InstagramBusiness query."
struct PrepareGetAccount {
    query: Arc<QueryStep<GetAccountInput, GetAccountOperation>>,
}
impl Step for PrepareGetAccount {
    type Input = GetAccountRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetAccountInput {
            ig_user_id: request.ig_user_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetAccountInput, GetAccountOperation>,
        >(&self.query, filters))
    }
}

struct GetAccountFlow {
    start: PrepareGetAccount,
    query: Arc<QueryStep<GetAccountInput, GetAccountOperation>>,
    complete: CompleteGetAccount,
}

impl GetAccountFlow {
    fn new(operation: GetAccountOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetAccount;
        let config = QueryStepConfig::new(
            "GetAccount",
            StepAnnotations::new(
                "get-account",
                "GetAccount",
                "Read the public identity and media count of a professional account.",
            ),
            operation,
            ConnectionRef::new("instagram-business", CONNECTION_NAME),
            |input: &GetAccountInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_account_step(config)?);
        Ok(Self {
            start: PrepareGetAccount {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetAccountFlow {
    type StartInput = GetAccountRequest;

    fn flow_type(&self) -> &'static str {
        "RustInstagramBusinessGetAccount"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetAccountInput, GetAccountOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetAccountFlow::new(client.get_account())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getAccount")?;
    let client = fixture.client()?;
    let result: InstagramAccount = support::read_once(
        || GetAccountFlow::new(client.get_account()),
        GetAccountRequest {
            ig_user_id: "17800000000000001".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
