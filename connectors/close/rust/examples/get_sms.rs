// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_close::{Client, GetSMSInput, GetSMSOperation, SMSActivity, new_get_sms_step};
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
struct GetSMSRequest {
    sms_id: String,
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete the Flow with the selected Close result."
struct CompleteGetSMS;

impl Step for CompleteGetSMS {
    type Input = QueryResult<Option<SMSActivity>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the selected sms from Close."
struct PrepareGetSMS {
    query: Arc<QueryStep<GetSMSInput, GetSMSOperation>>,
}
impl Step for PrepareGetSMS {
    type Input = GetSMSRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let query_input = GetSMSInput {
            sms_id: input.sms_id,
        };
        Ok(
            StepDecision::go_to::<QueryStep<GetSMSInput, GetSMSOperation>>(
                &self.query,
                query_input,
            ),
        )
    }
}

struct GetSMSFlow {
    start: PrepareGetSMS,
    query: Arc<QueryStep<GetSMSInput, GetSMSOperation>>,
    complete: CompleteGetSMS,
}

impl GetSMSFlow {
    fn new(operation: GetSMSOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetSMS;
        let config = QueryStepConfig::new(
            "GetSMS",
            StepAnnotations::new("close", "GetSMS", "Read the selected sms from Close."),
            operation,
            ConnectionRef::new("close", CONNECTION_NAME),
            |input: &GetSMSInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_sms_step(config)?);
        Ok(Self {
            start: PrepareGetSMS {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetSMSFlow {
    type StartInput = GetSMSRequest;

    fn flow_type(&self) -> &'static str {
        "RustCloseGetSMS"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetSMSInput, GetSMSOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetSMSFlow::new(client.get_sms())?)
}

#[test]
fn retries_and_returns_get_sms() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("getSMS")?;
    let client = provider.client()?;
    let result: SMSActivity = support::read_once(
        || GetSMSFlow::new(client.get_sms()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
