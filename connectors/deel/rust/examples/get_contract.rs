// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_deel::{
    Client, ContractStatus, GetContractInput, GetContractOperation, new_get_contract_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "deel";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct GetContractRequest {
    contract_id: String,
}

// dex:group group-id:get-contract group-label:"GetContract"
// dex:explanation text:"Complete the Flow with the selected Deel result."
struct CompleteGetContract;

impl Step for CompleteGetContract {
    type Input = QueryResult<Option<ContractStatus>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:deel group-label:"Deel"
// dex:explanation text:"Map the caller's selection to the Deel query."
struct PrepareGetContract {
    query: Arc<QueryStep<GetContractInput, GetContractOperation>>,
}
impl Step for PrepareGetContract {
    type Input = GetContractRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetContractInput {
            contract_id: input.contract_id,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetContractInput, GetContractOperation>,
        >(&self.query, filters))
    }
}

struct GetContractFlow {
    start: PrepareGetContract,
    query: Arc<QueryStep<GetContractInput, GetContractOperation>>,
    complete: CompleteGetContract,
}

impl GetContractFlow {
    fn new(operation: GetContractOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetContract;
        let config = QueryStepConfig::new(
            "GetContract",
            StepAnnotations::new(
                "get-contract",
                "GetContract",
                "Read the selected Deel contract.",
            ),
            operation,
            ConnectionRef::new("deel", CONNECTION_NAME),
            |input: &GetContractInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_contract_step(config)?);
        Ok(Self {
            start: PrepareGetContract {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetContractFlow {
    type StartInput = GetContractRequest;

    fn flow_type(&self) -> &'static str {
        "RustDeelGetContract"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetContractInput, GetContractOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetContractFlow::new(client.get_contract())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new("getContract-found"));
    let client = fixture.client()?;
    let result: ContractStatus = support::read_once(
        || GetContractFlow::new(client.get_contract()),
        serde_json::from_value(fixture.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        fixture.scenario["expected"]["output"]
    );
    assert_eq!(fixture.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
