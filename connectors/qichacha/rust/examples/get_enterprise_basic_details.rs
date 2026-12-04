// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_qichacha::{
    Client, GetEnterpriseBasicDetailsInput, GetEnterpriseBasicDetailsOperation,
    GetEnterpriseBasicDetailsOutput, new_get_enterprise_basic_details_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "qichacha";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct EnterpriseDetailsRequest {
    keyword: String,
}

// dex:group group-id:get-enterprise-basic-details group-label:"GetEnterpriseBasicDetails"
// dex:explanation text:"Complete the Flow with the selected Qichacha result."
struct CompleteGetEnterpriseBasicDetails;

impl Step for CompleteGetEnterpriseBasicDetails {
    type Input = QueryResult<Option<GetEnterpriseBasicDetailsOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:qichacha group-label:"Qichacha"
// dex:explanation text:"Map the caller's selection to the Qichacha query."
struct PrepareGetEnterpriseBasicDetails {
    query: Arc<QueryStep<GetEnterpriseBasicDetailsInput, GetEnterpriseBasicDetailsOperation>>,
}
impl Step for PrepareGetEnterpriseBasicDetails {
    type Input = EnterpriseDetailsRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetEnterpriseBasicDetailsInput {
            keyword: request.keyword,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetEnterpriseBasicDetailsInput, GetEnterpriseBasicDetailsOperation>,
        >(&self.query, filters))
    }
}

struct GetEnterpriseBasicDetailsFlow {
    start: PrepareGetEnterpriseBasicDetails,
    query: Arc<QueryStep<GetEnterpriseBasicDetailsInput, GetEnterpriseBasicDetailsOperation>>,
    complete: CompleteGetEnterpriseBasicDetails,
}

impl GetEnterpriseBasicDetailsFlow {
    fn new(operation: GetEnterpriseBasicDetailsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetEnterpriseBasicDetails;
        let config = QueryStepConfig::new(
            "GetEnterpriseBasicDetails",
            StepAnnotations::new(
                "get-enterprise-basic-details",
                "GetEnterpriseBasicDetails",
                "Read mainland enterprise registration details.",
            ),
            operation,
            ConnectionRef::new("qichacha", CONNECTION_NAME),
            |input: &GetEnterpriseBasicDetailsInput| input.clone(),
            BTreeMap::from([("fetched".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_enterprise_basic_details_step(config)?);
        Ok(Self {
            start: PrepareGetEnterpriseBasicDetails {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetEnterpriseBasicDetailsFlow {
    type StartInput = EnterpriseDetailsRequest;

    fn flow_type(&self) -> &'static str {
        "RustQichachaGetEnterpriseBasicDetails"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetEnterpriseBasicDetailsInput, GetEnterpriseBasicDetailsOperation>>(
                &self.query,
            )
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetEnterpriseBasicDetailsFlow::new(
        client.get_enterprise_basic_details(),
    )?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getEnterpriseBasicDetails")?;
    let client = fixture.client()?;
    let result: GetEnterpriseBasicDetailsOutput = support::read_once(
        || GetEnterpriseBasicDetailsFlow::new(client.get_enterprise_basic_details()),
        EnterpriseDetailsRequest {
            keyword: "示例科技有限公司".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
