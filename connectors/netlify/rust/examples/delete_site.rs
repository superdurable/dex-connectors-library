// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_netlify::{
    Client, DeleteSiteInput, DeleteSiteOperation, DeletedSite, new_delete_site_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "netlify";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct DeleteSiteRequest {
    site_id: String,
}

// dex:group group-id:close group-label:"Netlify"
// dex:explanation text:"Complete the Flow with the selected Netlify result."
struct CompleteDeleteSite;

impl Step for CompleteDeleteSite {
    type Input = MutationResult<Option<DeletedSite>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Netlify"
// dex:explanation text:"Delete the selected Netlify site."
struct PrepareDeleteSite {
    mutation: Arc<MutationStep<DeleteSiteInput, DeleteSiteOperation>>,
}
impl Step for PrepareDeleteSite {
    type Input = DeleteSiteRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            MutationStep<DeleteSiteInput, DeleteSiteOperation>,
        >(
            &self.mutation,
            DeleteSiteInput {
                site_id: input.site_id,
            },
        ))
    }
}

struct DeleteSiteFlow {
    start: PrepareDeleteSite,
    mutation: Arc<MutationStep<DeleteSiteInput, DeleteSiteOperation>>,
    complete: CompleteDeleteSite,
}

impl DeleteSiteFlow {
    fn new(operation: DeleteSiteOperation) -> Result<Self, ValidationError> {
        let complete = CompleteDeleteSite;
        let config = MutationStepConfig::new(
            "DeleteSite",
            StepAnnotations::new("netlify", "DeleteSite", "Delete the selected Netlify site."),
            operation,
            ConnectionRef::new("netlify", CONNECTION_NAME),
            |input: &DeleteSiteInput| input.clone(),
            BTreeMap::from([("deleted".to_owned(), BranchTarget::to(&complete))]),
        );
        let mutation = Arc::new(new_delete_site_step(config)?);
        Ok(Self {
            start: PrepareDeleteSite {
                mutation: mutation.clone(),
            },
            mutation,
            complete,
        })
    }
}

impl Flow for DeleteSiteFlow {
    type StartInput = DeleteSiteRequest;

    fn flow_type(&self) -> &'static str {
        "RustNetlifyDeleteSite"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<MutationStep<DeleteSiteInput, DeleteSiteOperation>>(&self.mutation)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(DeleteSiteFlow::new(client.delete_site())?)
}

#[test]
fn retries_and_returns_delete_site() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("deleteSite")?;
    let client = provider.client()?;
    let result: DeletedSite = support::read_once(
        || DeleteSiteFlow::new(client.delete_site()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
