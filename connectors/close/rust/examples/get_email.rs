// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, EmailActivity, GetEmailInput, GetEmailOperation, new_get_email_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "close";

/// Start input for the Close query.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetEmailRequest {
    email_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteGetEmail;

impl Step for CompleteGetEmail {
    type Input = QueryResult<Option<EmailActivity>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the selected email from Close."
struct PrepareGetEmail {
    query: Arc<QueryStep<GetEmailInput, GetEmailOperation>>,
}
impl Step for PrepareGetEmail {
    type Input = GetEmailRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = GetEmailInput {
            email_id: input.email_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetEmailInput, GetEmailOperation>,
        >(&self.query, query_input))
    }
}

struct GetEmailFlow {
    start: PrepareGetEmail,
    query: Arc<QueryStep<GetEmailInput, GetEmailOperation>>,
    complete: CompleteGetEmail,
}

impl GetEmailFlow {
    fn new(operation: GetEmailOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetEmail;
        let config = QueryStepConfig::new(
            "GetEmail",
            StepAnnotations::new("close", "GetEmail", "Read the selected email from Close."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &GetEmailInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_email_step(config)?);
        Ok(Self {
            start: PrepareGetEmail {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetEmailFlow {
    type StartInput = GetEmailRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseGetEmail"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetEmailInput, GetEmailOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetEmailFlow::new(client.get_email())?)
}

#[test]
fn retries_and_returns_get_email() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("getEmail")?;
    let client = provider.client()?;
    let result: EmailActivity = support::read_once(
        || GetEmailFlow::new(client.get_email()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
