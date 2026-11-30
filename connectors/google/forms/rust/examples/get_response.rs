// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_forms::{
    FormResponse, FormsClient, GetResponseInput, GetResponseOperation, new_get_response_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "google-forms-intake";

// dex:group group-id:google-forms group-label:"Google Forms resources"
// dex:explanation text:"Return the selected Google Forms resources to the caller."
struct ReturnFormResponse;

impl Step for ReturnFormResponse {
    type Input = QueryResult<Option<FormResponse>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetResponseFlow {
    query: QueryStep<GetResponseInput, GetResponseOperation>,
    complete: ReturnFormResponse,
}

impl GetResponseFlow {
    fn new(operation: GetResponseOperation) -> Result<Self, ValidationError> {
        let complete = ReturnFormResponse;
        let config = QueryStepConfig::new(
            "GetResponse",
            StepAnnotations::new(
                "google-forms",
                "Google Forms resources",
                "Read one submission and its answers.",
            ),
            operation,
            ConnectionRef::new("google", CONNECTION_NAME),
            |input: &GetResponseInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_response_step(config)?,
            complete,
        })
    }
}

impl Flow for GetResponseFlow {
    type StartInput = GetResponseInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleFormsGetResponse"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = FormsClient::from_project(&project, CONNECTION_NAME)?;
    support::serve(GetResponseFlow::new(queries.get_response())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getResponse-success")?;
    let queries = provider.client()?;
    let result: FormResponse = support::run_flow(
        || GetResponseFlow::new(queries.get_response()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
