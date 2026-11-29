// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, ExpenseRecord, GetExpenseInput, HarvestQuery, new_get_expense_step,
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
// dex:explanation text:"Return the selected expense."
struct ReturnHarvestRead;

impl Step for ReturnHarvestRead {
    type Input = QueryResult<Option<ExpenseRecord>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetExpenseFlow {
    query: QueryStep<GetExpenseInput, HarvestQuery<GetExpenseInput, ExpenseRecord>>,
    complete: ReturnHarvestRead,
}

impl GetExpenseFlow {
    fn new(
        operation: HarvestQuery<GetExpenseInput, ExpenseRecord>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnHarvestRead;
        let config = QueryStepConfig::new(
            "GetExpense",
            StepAnnotations::new(
                "harvest-read",
                "Harvest records",
                "Read the selected record from expenses.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &GetExpenseInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_expense_step(config)?,
            complete,
        })
    }
}

impl Flow for GetExpenseFlow {
    type StartInput = GetExpenseInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestGetExpense"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetExpenseFlow::new(client.get_expense())?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, ExpenseRecord>("getExpense", |client| {
        GetExpenseFlow::new(client.get_expense())
    })
}
