// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_yuandian::{
    Client, GetCompanyProfileInput, GetCompanyProfileOperation, GetCompanyProfileOutput,
    new_get_company_profile_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "yuandian";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct CompanyProfileRequest {
    credit_code: String,
}

// dex:group group-id:get-company-profile group-label:"GetCompanyProfile"
// dex:explanation text:"Complete the Flow with the selected Yuandian result."
struct CompleteGetCompanyProfile;

impl Step for CompleteGetCompanyProfile {
    type Input = QueryResult<Option<GetCompanyProfileOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:yuandian group-label:"Yuandian"
// dex:explanation text:"Map the caller's selection to the Yuandian query."
struct PrepareGetCompanyProfile {
    query: Arc<QueryStep<GetCompanyProfileInput, GetCompanyProfileOperation>>,
}
impl Step for PrepareGetCompanyProfile {
    type Input = CompanyProfileRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = GetCompanyProfileInput {
            credit_code: request.credit_code,
        };
        Ok(StepDecision::go_to::<
            QueryStep<GetCompanyProfileInput, GetCompanyProfileOperation>,
        >(&self.query, filters))
    }
}

struct GetCompanyProfileFlow {
    start: PrepareGetCompanyProfile,
    query: Arc<QueryStep<GetCompanyProfileInput, GetCompanyProfileOperation>>,
    complete: CompleteGetCompanyProfile,
}

impl GetCompanyProfileFlow {
    fn new(operation: GetCompanyProfileOperation) -> Result<Self, ValidationError> {
        let complete = CompleteGetCompanyProfile;
        let config = QueryStepConfig::new(
            "GetCompanyProfile",
            StepAnnotations::new(
                "get-company-profile",
                "GetCompanyProfile",
                "Read selected business registration facts for one company.",
            ),
            operation,
            ConnectionRef::new("yuandian", CONNECTION_NAME),
            |input: &GetCompanyProfileInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_get_company_profile_step(config)?);
        Ok(Self {
            start: PrepareGetCompanyProfile {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for GetCompanyProfileFlow {
    type StartInput = CompanyProfileRequest;

    fn flow_type(&self) -> &'static str {
        "RustYuandianGetCompanyProfile"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<GetCompanyProfileInput, GetCompanyProfileOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCompanyProfileFlow::new(client.get_company_profile())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::RecordedProviderServer::start("getCompanyProfile")?;
    let client = fixture.client()?;
    let result: GetCompanyProfileOutput = support::read_once(
        || GetCompanyProfileFlow::new(client.get_company_profile()),
        CompanyProfileRequest {
            credit_code: "91110108MA0074PN30".into(),
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
