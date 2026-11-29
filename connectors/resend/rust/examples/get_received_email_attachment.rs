// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, EmailAttachment, GetReceivedEmailAttachmentInput, GetReceivedEmailAttachmentOperation,
    new_get_received_email_attachment_step,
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

// dex:group group-id:get-received-email-attachment group-label:"Get received email attachment"
// dex:explanation text:"Return the EmailAttachment result."
struct ReturnEmailAttachment;

impl Step for ReturnEmailAttachment {
    type Input = QueryResult<Option<EmailAttachment>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetReceivedEmailAttachmentFlow {
    query: QueryStep<GetReceivedEmailAttachmentInput, GetReceivedEmailAttachmentOperation>,
    complete: ReturnEmailAttachment,
}

impl GetReceivedEmailAttachmentFlow {
    fn new(operation: GetReceivedEmailAttachmentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEmailAttachment;
        let config = QueryStepConfig::new(
            "GetReceivedEmailAttachment",
            StepAnnotations::new(
                "get-received-email-attachment",
                "Get received email attachment",
                "Get received email attachment from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetReceivedEmailAttachmentInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_received_email_attachment_step(config)?,
            complete,
        })
    }
}

impl Flow for GetReceivedEmailAttachmentFlow {
    type StartInput = GetReceivedEmailAttachmentInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetReceivedEmailAttachment"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetReceivedEmailAttachmentFlow::new(
        client.get_received_email_attachment(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, EmailAttachment>("getReceivedEmailAttachment", |client| {
        GetReceivedEmailAttachmentFlow::new(client.get_received_email_attachment())
    })
}
