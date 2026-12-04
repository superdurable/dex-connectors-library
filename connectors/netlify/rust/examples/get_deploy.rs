// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_netlify::{
    Client, Deploy, GetDeployInput, GetDeployOperation, new_get_deploy_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "netlify";

#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetDeployRequest {
    site_id: String,
    deploy_id: String,
}

// dex:group group-id:close group-label:"Netlify"
// dex:explanation text:"Complete the Flow with the selected Netlify result."
struct CompleteGetDeploy;

impl Step for CompleteGetDeploy {
    type Input = QueryResult<Option<Deploy>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:close group-label:"Netlify"
// dex:explanation text:"Read one deploy belonging to a site."
struct PrepareGetDeploy {
    query: Arc<QueryStep<GetDeployInput, GetDeployOperation>>,
}
impl Step for PrepareGetDeploy {
    type Input = GetDeployRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::go_to::<
            QueryStep<GetDeployInput, GetDeployOperation>,
        >(
            &self.query,
            GetDeployInput {
                site_id: input.site_id,
                deploy_id: input.deploy_id,
            },
        ))
    }
}

struct GetDeployFlow {
    start: PrepareGetDeploy,
    query: Arc<QueryStep<GetDeployInput, GetDeployOperation>>,
    complete: CompleteGetDeploy,
}

impl GetDeployFlow {
    fn new(operation: GetDeployOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetDeploy;
        let config = QueryStepConfig::new(
            "GetDeploy",
            StepAnnotations::new(
                "netlify",
                "GetDeploy",
                "Read one deploy belonging to a site.",
            ),
            operation,
            ConnectionRef::new("netlify", CONNECTION_NAME),
            |input: &GetDeployInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_deploy_step(config)?);
        Ok(Self {
            start: PrepareGetDeploy {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetDeployFlow {
    type StartInput = GetDeployRequest;

    fn flow_type(&self) -> &'static str {
        "RustNetlifyGetDeploy"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetDeployInput, GetDeployOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetDeployFlow::new(client.get_deploy())?)
}

#[test]
fn retries_and_returns_get_deploy() -> Result<(), Box<dyn Error>> {
    let provider = support::fixture::RecordApi::start("getDeploy")?;
    let client = provider.client()?;
    let result: Deploy = support::read_once(
        || GetDeployFlow::new(client.get_deploy()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    provider.verify();
    Ok(())
}
