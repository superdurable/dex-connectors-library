// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, EmailPage, ListEmailsInput, ListEmailsOperation, new_list_emails_step,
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
struct ListEmailsRequest {
    lead_id: String,
    #[serde(default)]
    skip: i64,
    #[serde(default)]
    limit: i64,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteListEmails;

impl Step for CompleteListEmails {
    type Input = QueryResult<Option<EmailPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read a page of emails from Close."
struct PrepareListEmails {
    query: Arc<QueryStep<ListEmailsInput, ListEmailsOperation>>,
}
impl Step for PrepareListEmails {
    type Input = ListEmailsRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = ListEmailsInput {
            lead_id: input.lead_id,
            skip: input.skip,
            limit: input.limit,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListEmailsInput, ListEmailsOperation>,
        >(&self.query, query_input))
    }
}

struct ListEmailsFlow {
    start: PrepareListEmails,
    query: Arc<QueryStep<ListEmailsInput, ListEmailsOperation>>,
    complete: CompleteListEmails,
}

impl ListEmailsFlow {
    fn new(operation: ListEmailsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListEmails;
        let config = QueryStepConfig::new(
            "ListEmails",
            StepAnnotations::new("close", "ListEmails", "Read a page of emails from Close."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &ListEmailsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_emails_step(config)?);
        Ok(Self {
            start: PrepareListEmails {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListEmailsFlow {
    type StartInput = ListEmailsRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseListEmails"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListEmailsInput, ListEmailsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListEmailsFlow::new(client.list_emails())?)
}

#[test]
fn retries_and_returns_list_emails() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listEmails")?;
    let client = provider.client()?;
    let result: EmailPage = support::read_once(
        || ListEmailsFlow::new(client.list_emails()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
