// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ListSuppressionsInput, ListSuppressionsOperation, SuppressionPage,
    new_list_suppressions_step,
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

// dex:group group-id:list-suppressions group-label:"List suppressions"
// dex:explanation text:"Return the SuppressionPage result."
struct ReturnSuppressionPage;

impl Step for ReturnSuppressionPage {
    type Input = QueryResult<Option<SuppressionPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListSuppressionsFlow {
    query: QueryStep<ListSuppressionsInput, ListSuppressionsOperation>,
    complete: ReturnSuppressionPage,
}

impl ListSuppressionsFlow {
    fn new(operation: ListSuppressionsOperation) -> Result<Self, ValidationError> {
        let complete = ReturnSuppressionPage;
        let config = QueryStepConfig::new(
            "ListSuppressions",
            StepAnnotations::new(
                "list-suppressions",
                "List suppressions",
                "List suppressions from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListSuppressionsInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_suppressions_step(config)?,
            complete,
        })
    }
}

impl Flow for ListSuppressionsFlow {
    type StartInput = ListSuppressionsInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListSuppressions"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListSuppressionsFlow::new(client.list_suppressions())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, SuppressionPage>("listSuppressions", |client| {
        ListSuppressionsFlow::new(client.list_suppressions())
    })
}
