// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{Client, Email, GetEmailInput, GetEmailOperation, new_get_email_step};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:get-email group-label:"Read email"
// dex:explanation text:"Return the Email result."
struct ReturnEmail;

impl Step for ReturnEmail {
    type Input = QueryResult<Option<Email>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetEmailFlow {
    query: QueryStep<GetEmailInput, GetEmailOperation>,
    complete: ReturnEmail,
}

impl GetEmailFlow {
    fn new(operation: GetEmailOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEmail;
        let config = QueryStepConfig::new(
            "GetEmail",
            StepAnnotations::new("get-email", "Read email", "Read one email from Resend."),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetEmailInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_email_step(config)?,
            complete,
        })
    }
}

impl Flow for GetEmailFlow {
    type StartInput = GetEmailInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetEmail"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetEmailFlow::new(client.get_email())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, Email>("getEmail", |client| {
        GetEmailFlow::new(client.get_email())
    })
}
