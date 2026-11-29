// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, EmailAttachmentPage, ListEmailAttachmentsInput, ListEmailAttachmentsOperation,
    new_list_email_attachments_step,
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

// dex:group group-id:list-email-attachments group-label:"List email attachments"
// dex:explanation text:"Return the EmailAttachmentPage result."
struct ReturnEmailAttachmentPage;

impl Step for ReturnEmailAttachmentPage {
    type Input = QueryResult<Option<EmailAttachmentPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListEmailAttachmentsFlow {
    query: QueryStep<ListEmailAttachmentsInput, ListEmailAttachmentsOperation>,
    complete: ReturnEmailAttachmentPage,
}

impl ListEmailAttachmentsFlow {
    fn new(operation: ListEmailAttachmentsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEmailAttachmentPage;
        let config = QueryStepConfig::new(
            "ListEmailAttachments",
            StepAnnotations::new(
                "list-email-attachments",
                "List email attachments",
                "List email attachments from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListEmailAttachmentsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_email_attachments_step(config)?,
            complete,
        })
    }
}

impl Flow for ListEmailAttachmentsFlow {
    type StartInput = ListEmailAttachmentsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListEmailAttachments"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListEmailAttachmentsFlow::new(
        client.list_email_attachments(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, EmailAttachmentPage>("listEmailAttachments", |client| {
        ListEmailAttachmentsFlow::new(client.list_email_attachments())
    })
}
