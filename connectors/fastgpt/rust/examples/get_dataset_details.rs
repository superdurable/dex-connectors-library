// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_fastgpt::{
    Client, GetDatasetDetailsInput, GetDatasetDetailsOperation, GetDatasetDetailsOutput,
    new_get_dataset_details_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "fastgpt";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct DatasetDetailsRequest {
    id: String,
}

// dex:group group-id:get-dataset-details group-label:"GetDatasetDetails"
// dex:explanation text:"Complete the Flow with the selected FastGPT result."
struct CompleteGetDatasetDetails;

impl Step for CompleteGetDatasetDetails {
    type Input = QueryResult<Option<GetDatasetDetailsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:fastgpt group-label:"FastGPT"
// dex:explanation text:"Map the caller's selection to the FastGPT query."
struct PrepareGetDatasetDetails {
    query: Arc<QueryStep<GetDatasetDetailsInput, GetDatasetDetailsOperation>>,
}
impl Step for PrepareGetDatasetDetails {
    type Input = DatasetDetailsRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetDatasetDetailsInput { id: request.id };
        Ok(StepDecision::go_to::<
            QueryStep<GetDatasetDetailsInput, GetDatasetDetailsOperation>,
        >(&self.query, filters))
    }
}

struct GetDatasetDetailsFlow {
    start: PrepareGetDatasetDetails,
    query: Arc<QueryStep<GetDatasetDetailsInput, GetDatasetDetailsOperation>>,
    complete: CompleteGetDatasetDetails,
}

impl GetDatasetDetailsFlow {
    fn new(operation: GetDatasetDetailsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetDatasetDetails;
        let config = QueryStepConfig::new(
            "GetDatasetDetails",
            StepAnnotations::new(
                "get-dataset-details",
                "GetDatasetDetails",
                "Read metadata for a FastGPT knowledge base.",
            ),
            operation,
            ConnectionRef::new("fastgpt", CONNECTION_NAME),
            |input: &GetDatasetDetailsInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_dataset_details_step(config)?);
        Ok(Self {
            start: PrepareGetDatasetDetails {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetDatasetDetailsFlow {
    type StartInput = DatasetDetailsRequest;

    fn flow_type(&self) -> &'static str {
        "RustFastGPTGetDatasetDetails"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetDatasetDetailsInput, GetDatasetDetailsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetDatasetDetailsFlow::new(client.get_dataset_details())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getDatasetDetails")?;
    let client = fixture.client()?;
    let result: GetDatasetDetailsOutput = support::read_once(
        || GetDatasetDetailsFlow::new(client.get_dataset_details()),
        DatasetDetailsRequest {
            id: "65abc9bd9d1448617cba5e6c".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
