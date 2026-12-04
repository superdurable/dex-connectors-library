// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, EmailAttachment, GetEmailAttachmentInput, GetEmailAttachmentOperation,
    new_get_email_attachment_step,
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

// dex:group group-id:get-email-attachment group-label:"Get email attachment"
// dex:explanation text:"Return the EmailAttachment result."
struct ReturnEmailAttachment;

impl Step for ReturnEmailAttachment {
    type Input = QueryResult<Option<EmailAttachment>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetEmailAttachmentFlow {
    query: QueryStep<GetEmailAttachmentInput, GetEmailAttachmentOperation>,
    complete: ReturnEmailAttachment,
}

impl GetEmailAttachmentFlow {
    fn new(operation: GetEmailAttachmentOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEmailAttachment;
        let config = QueryStepConfig::new(
            "GetEmailAttachment",
            StepAnnotations::new(
                "get-email-attachment",
                "Get email attachment",
                "Get email attachment from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &GetEmailAttachmentInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_email_attachment_step(config)?,
            complete,
        })
    }
}

impl Flow for GetEmailAttachmentFlow {
    type StartInput = GetEmailAttachmentInput;

    fn flow_type(&self) -> &'static str {
        "RustResendGetEmailAttachment"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetEmailAttachmentFlow::new(client.get_email_attachment())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, EmailAttachment>("getEmailAttachment", |client| {
        GetEmailAttachmentFlow::new(client.get_email_attachment())
    })
}
