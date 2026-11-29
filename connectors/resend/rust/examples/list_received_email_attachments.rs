// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, EmailAttachmentPage, ListReceivedEmailAttachmentsInput,
    ListReceivedEmailAttachmentsOperation, new_list_received_email_attachments_step,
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

// dex:group group-id:list-received-email-attachments group-label:"List received email attachments"
// dex:explanation text:"Return the EmailAttachmentPage result."
struct ReturnEmailAttachmentPage;

impl Step for ReturnEmailAttachmentPage {
    type Input = QueryResult<Option<EmailAttachmentPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListReceivedEmailAttachmentsFlow {
    query: QueryStep<ListReceivedEmailAttachmentsInput, ListReceivedEmailAttachmentsOperation>,
    complete: ReturnEmailAttachmentPage,
}

impl ListReceivedEmailAttachmentsFlow {
    fn new(operation: ListReceivedEmailAttachmentsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEmailAttachmentPage;
        let config = QueryStepConfig::new(
            "ListReceivedEmailAttachments",
            StepAnnotations::new(
                "list-received-email-attachments",
                "List received email attachments",
                "List received email attachments from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListReceivedEmailAttachmentsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_received_email_attachments_step(config)?,
            complete,
        })
    }
}

impl Flow for ListReceivedEmailAttachmentsFlow {
    type StartInput = ListReceivedEmailAttachmentsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListReceivedEmailAttachments"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListReceivedEmailAttachmentsFlow::new(
        client.list_received_email_attachments(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, EmailAttachmentPage>(
        "listReceivedEmailAttachments",
        |client| ListReceivedEmailAttachmentsFlow::new(client.list_received_email_attachments()),
    )
}
