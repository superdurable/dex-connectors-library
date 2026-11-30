// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_forms::{
    FormsClient, ListResponsesInput, ListResponsesOperation, ResponsePage, new_list_responses_step,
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
struct ReturnResponsePage;

impl Step for ReturnResponsePage {
    type Input = QueryResult<Option<ResponsePage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListResponsesFlow {
    query: QueryStep<ListResponsesInput, ListResponsesOperation>,
    complete: ReturnResponsePage,
}

impl ListResponsesFlow {
    fn new(operation: ListResponsesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnResponsePage;
        let config = QueryStepConfig::new(
            "ListResponses",
            StepAnnotations::new(
                "google-forms",
                "Google Forms resources",
                "Read one bounded page of submissions.",
            ),
            operation,
            ConnectionRef::new("google", CONNECTION_NAME),
            |input: &ListResponsesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_responses_step(config)?,
            complete,
        })
    }
}

impl Flow for ListResponsesFlow {
    type StartInput = ListResponsesInput;

    fn flow_type(&self) -> &'static str {
        "RustGoogleFormsListResponses"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let queries = FormsClient::from_project(&project, CONNECTION_NAME)?;
    support::serve(ListResponsesFlow::new(queries.list_responses())?)
}

#[test]
fn read_resource_with_retry() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordedProvider::new("listResponses-success")?;
    let queries = provider.client()?;
    let result: ResponsePage = support::run_flow(
        || ListResponsesFlow::new(queries.list_responses()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
