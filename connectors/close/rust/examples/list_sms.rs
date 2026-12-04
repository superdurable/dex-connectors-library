// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{Client, ListSMSInput, ListSMSOperation, SMSPage, new_list_sms_step};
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
struct ListSMSRequest {
    lead_id: String,
    #[serde(default)]
    skip: i64,
    #[serde(default)]
    limit: i64,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteListSMS;

impl Step for CompleteListSMS {
    type Input = QueryResult<Option<SMSPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read a page of sMS from Close."
struct PrepareListSMS {
    query: Arc<QueryStep<ListSMSInput, ListSMSOperation>>,
}
impl Step for PrepareListSMS {
    type Input = ListSMSRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = ListSMSInput {
            lead_id: input.lead_id,
            skip: input.skip,
            limit: input.limit,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListSMSInput, ListSMSOperation>,
        >(&self.query, query_input))
    }
}

struct ListSMSFlow {
    start: PrepareListSMS,
    query: Arc<QueryStep<ListSMSInput, ListSMSOperation>>,
    complete: CompleteListSMS,
}

impl ListSMSFlow {
    fn new(operation: ListSMSOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListSMS;
        let config = QueryStepConfig::new(
            "ListSMS",
            StepAnnotations::new("close", "ListSMS", "Read a page of sMS from Close."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &ListSMSInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_sms_step(config)?);
        Ok(Self {
            start: PrepareListSMS {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListSMSFlow {
    type StartInput = ListSMSRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseListSMS"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListSMSInput, ListSMSOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListSMSFlow::new(client.list_sms())?)
}

#[test]
fn retries_and_returns_list_sms() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("listSMS")?;
    let client = provider.client()?;
    let result: SMSPage = support::read_once(
        || ListSMSFlow::new(client.list_sms()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
