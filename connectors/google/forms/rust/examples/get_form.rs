// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_forms::{
    Form, FormsClient, GetFormInput, GetFormOperation, new_get_form_step,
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
struct ReturnForm;

impl Step for ReturnForm {
    type Input = QueryResult<Option<Form>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetFormFlow {
    query: QueryStep<GetFormInput, GetFormOperation>,
    complete: ReturnForm,
}

impl GetFormFlow {
    fn new(operation: GetFormOperation) -> Result<Self, ValidationError> {
        let complete = ReturnForm;
        let config = QueryStepConfig::new(
            "GetForm",
            StepAnnotations::new(
                "google-forms",
                "Google Forms resources",
                "Read form items and questions in display order.",
            ),
            operation,
            ConnectionRef::new("google", CONNECTION_NAME),
            |input: &GetFormInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_form_step(config)?,
            complete,
        })
    }
}

impl Flow for GetFormFlow {
    type StartInput = GetFormInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleFormsGetForm"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = FormsClient::from_project(&project, CONNECTION_NAME)?;
    support::serve(GetFormFlow::new(queries.get_form())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("getForm-success")?;
    let queries = provider.client()?;
    let result: Form = support::run_flow(
        || GetFormFlow::new(queries.get_form()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
