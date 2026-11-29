// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, GetReceivedEmailInput, GetReceivedEmailOperation, ReceivedEmail,
    new_get_received_email_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "resend";

// dex:group group-id:get-received-email group-label:"Get received email"
// dex:explanation text:"Return the ReceivedEmail result."
struct ReturnReceivedEmail;

impl Step for ReturnReceivedEmail {
    type Input = QueryResult<Option<ReceivedEmail>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetReceivedEmailFlow {
    query: QueryStep<GetReceivedEmailInput, GetReceivedEmailOperation>,
    complete: ReturnReceivedEmail,
}

impl GetReceivedEmailFlow {
    fn new(operation: GetReceivedEmailOperation) -> Result<Self, ValidationError> {
        let complete = ReturnReceivedEmail;
        let config = QueryStepConfig::new(
            "GetReceivedEmail",
            StepAnnotations::new(
                "get-received-email",
                "Get received email",
                "Get received email from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetReceivedEmailInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_received_email_step(config)?,
            complete,
        })
    }
}

impl Flow for GetReceivedEmailFlow {
    type StartInput = GetReceivedEmailInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetReceivedEmail"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetReceivedEmailFlow::new(client.get_received_email())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ReceivedEmail>("getReceivedEmail", |client| {
        GetReceivedEmailFlow::new(client.get_received_email())
    })
}
