// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, ContactPage, ListContactsInput, ListContactsOperation, new_list_contacts_step,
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
struct ListContactsRequest {
    lead_id: String,
    #[serde(default)]
    skip: i64,
    #[serde(default)]
    limit: i64,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteListContacts;

impl Step for CompleteListContacts {
    type Input = QueryResult<Option<ContactPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read a page of contacts from Close."
struct PrepareListContacts {
    query: Arc<QueryStep<ListContactsInput, ListContactsOperation>>,
}
impl Step for PrepareListContacts {
    type Input = ListContactsRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = ListContactsInput {
            lead_id: input.lead_id,
            skip: input.skip,
            limit: input.limit,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListContactsInput, ListContactsOperation>,
        >(&self.query, query_input))
    }
}

struct ListContactsFlow {
    start: PrepareListContacts,
    query: Arc<QueryStep<ListContactsInput, ListContactsOperation>>,
    complete: CompleteListContacts,
}

impl ListContactsFlow {
    fn new(operation: ListContactsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListContacts;
        let config = QueryStepConfig::new(
            "ListContacts",
            StepAnnotations::new(
                "close",
                "ListContacts",
                "Read a page of contacts from Close.",
            ),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &ListContactsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_contacts_step(config)?);
        Ok(Self {
            start: PrepareListContacts {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListContactsFlow {
    type StartInput = ListContactsRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseListContacts"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListContactsInput, ListContactsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListContactsFlow::new(client.list_contacts())?)
}

#[test]
fn retries_and_returns_list_contacts() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listContacts")?;
    let client = provider.client()?;
    let result: ContactPage = support::read_once(
        || ListContactsFlow::new(client.list_contacts()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
