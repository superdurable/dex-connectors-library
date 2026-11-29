// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, EstimatePage, HarvestQuery, ListEstimatesInput, new_list_estimates_step,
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
// dex:explanation text:"Return the requested estimates page."
struct ReturnHarvestRead;

impl Step for ReturnHarvestRead {
    type Input = QueryResult<Option<EstimatePage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListEstimatesFlow {
    query: QueryStep<ListEstimatesInput, HarvestQuery<ListEstimatesInput, EstimatePage>>,
    complete: ReturnHarvestRead,
}

impl ListEstimatesFlow {
    fn new(
        operation: HarvestQuery<ListEstimatesInput, EstimatePage>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnHarvestRead;
        let config = QueryStepConfig::new(
            "ListEstimates",
            StepAnnotations::new(
                "harvest-read",
                "Harvest records",
                "Read the selected page of estimates.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &ListEstimatesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_estimates_step(config)?,
            complete,
        })
    }
}

impl Flow for ListEstimatesFlow {
    type StartInput = ListEstimatesInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestListEstimates"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListEstimatesFlow::new(client.list_estimates())?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, EstimatePage>("listEstimates", |client| {
        ListEstimatesFlow::new(client.list_estimates())
    })
}
