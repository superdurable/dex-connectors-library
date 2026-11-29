// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_resend::{
    Client, ListTemplatesInput, ListTemplatesOperation, TemplatePage, new_list_templates_step,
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

// dex:group group-id:list-templates group-label:"List templates"
// dex:explanation text:"Return the TemplatePage result."
struct ReturnTemplatePage;

impl Step for ReturnTemplatePage {
    type Input = QueryResult<Option<TemplatePage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListTemplatesFlow {
    query: QueryStep<ListTemplatesInput, ListTemplatesOperation>,
    complete: ReturnTemplatePage,
}

impl ListTemplatesFlow {
    fn new(operation: ListTemplatesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnTemplatePage;
        let config = QueryStepConfig::new(
            "ListTemplates",
            StepAnnotations::new(
                "list-templates",
                "List templates",
                "List templates from Resend.",
            ),
            operation,
            ConnectionRef::new("resend", CONNECTION_NAME),
            |input: &ListTemplatesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_templates_step(config)?,
            complete,
        })
    }
}

impl Flow for ListTemplatesFlow {
    type StartInput = ListTemplatesInput;

    fn flow_type(&self) -> &'static str {
        "RustResendListTemplates"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListTemplatesFlow::new(client.list_templates())?)
}
#[test]
fn retries_and_completes() -> Result<(), Box<dyn Error>> {
    support::fixture::read_fixture::<_, TemplatePage>("listTemplates", |client| {
        ListTemplatesFlow::new(client.list_templates())
    })
}
