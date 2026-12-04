// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, InboxLabelList, ListInboxLabelsInput, ListInboxLabelsOperation,
    new_list_inbox_labels_step,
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

// dex:group group-id:list-inbox-labels group-label:"List inbox labels"
// dex:explanation text:"Return the InboxLabelList result."
struct ReturnInboxLabelList;

impl Step for ReturnInboxLabelList {
    type Input = QueryResult<Option<InboxLabelList>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListInboxLabelsFlow {
    query: QueryStep<ListInboxLabelsInput, ListInboxLabelsOperation>,
    complete: ReturnInboxLabelList,
}

impl ListInboxLabelsFlow {
    fn new(operation: ListInboxLabelsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnInboxLabelList;
        let config = QueryStepConfig::new(
            "ListInboxLabels",
            StepAnnotations::new(
                "list-inbox-labels",
                "List inbox labels",
                "List inbox labels from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListInboxLabelsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_inbox_labels_step(config)?,
            complete,
        })
    }
}

impl Flow for ListInboxLabelsFlow {
    type StartInput = ListInboxLabelsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListInboxLabels"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListInboxLabelsFlow::new(client.list_inbox_labels())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, InboxLabelList>("listInboxLabels", |client| {
        ListInboxLabelsFlow::new(client.list_inbox_labels())
    })
}
