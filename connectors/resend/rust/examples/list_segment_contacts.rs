// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ContactPage, ListSegmentContactsInput, ListSegmentContactsOperation,
    new_list_segment_contacts_step,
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

// dex:group group-id:list-segment-contacts group-label:"List segment contacts"
// dex:explanation text:"Return the ContactPage result."
struct ReturnContactPage;

impl Step for ReturnContactPage {
    type Input = QueryResult<Option<ContactPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListSegmentContactsFlow {
    query: QueryStep<ListSegmentContactsInput, ListSegmentContactsOperation>,
    complete: ReturnContactPage,
}

impl ListSegmentContactsFlow {
    fn new(operation: ListSegmentContactsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnContactPage;
        let config = QueryStepConfig::new(
            "ListSegmentContacts",
            StepAnnotations::new(
                "list-segment-contacts",
                "List segment contacts",
                "List segment contacts from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListSegmentContactsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_segment_contacts_step(config)?,
            complete,
        })
    }
}

impl Flow for ListSegmentContactsFlow {
    type StartInput = ListSegmentContactsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListSegmentContacts"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListSegmentContactsFlow::new(
        client.list_segment_contacts(),
    )?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, ContactPage>("listSegmentContacts", |client| {
        ListSegmentContactsFlow::new(client.list_segment_contacts())
    })
}
