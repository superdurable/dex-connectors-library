// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{
    Client, Contact, GetContactInput, GetContactOperation, new_get_contact_step,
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
struct GetContactRequest {
    contact_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteGetContact;

impl Step for CompleteGetContact {
    type Input = QueryResult<Option<Contact>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the selected contact from Close."
struct PrepareGetContact {
    query: Arc<QueryStep<GetContactInput, GetContactOperation>>,
}
impl Step for PrepareGetContact {
    type Input = GetContactRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = GetContactInput {
            contact_id: input.contact_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetContactInput, GetContactOperation>,
        >(&self.query, query_input))
    }
}

struct GetContactFlow {
    start: PrepareGetContact,
    query: Arc<QueryStep<GetContactInput, GetContactOperation>>,
    complete: CompleteGetContact,
}

impl GetContactFlow {
    fn new(operation: GetContactOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetContact;
        let config = QueryStepConfig::new(
            "GetContact",
            StepAnnotations::new(
                "close",
                "GetContact",
                "Read the selected contact from Close.",
            ),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &GetContactInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_contact_step(config)?);
        Ok(Self {
            start: PrepareGetContact {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetContactFlow {
    type StartInput = GetContactRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseGetContact"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetContactInput, GetContactOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetContactFlow::new(client.get_contact())?)
}

#[test]
fn retries_and_returns_get_contact() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("getContact")?;
    let client = provider.client()?;
    let result: Contact = support::read_once(
        || GetContactFlow::new(client.get_contact()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
