// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, CompanyRecord, GetCompanyInput, HarvestQuery, new_get_company_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "harvest";

// dex:group group-id:harvest-read group-label:"Harvest records"
// dex:explanation text:"Return the selected company."
struct ReturnHarvestRead;

impl Step for ReturnHarvestRead {
    type Input = QueryResult<Option<CompanyRecord>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetCompanyFlow {
    query: QueryStep<GetCompanyInput, HarvestQuery<GetCompanyInput, CompanyRecord>>,
    complete: ReturnHarvestRead,
}

impl GetCompanyFlow {
    fn new(
        operation: HarvestQuery<GetCompanyInput, CompanyRecord>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnHarvestRead;
        let config = QueryStepConfig::new(
            "GetCompany",
            StepAnnotations::new(
                "harvest-read",
                "Harvest records",
                "Read the selected record from company.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &GetCompanyInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_company_step(config)?,
            complete,
        })
    }
}

impl Flow for GetCompanyFlow {
    type StartInput = GetCompanyInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestGetCompany"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetCompanyFlow::new(client.get_company())?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, CompanyRecord>("getCompany", |client| {
        GetCompanyFlow::new(client.get_company())
    })
}
