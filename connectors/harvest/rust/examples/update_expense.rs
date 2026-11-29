// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_harvest::{
    Client, ExpenseRecord, HarvestUpdate, UpdateExpenseInput, new_update_expense_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "harvest";

// dex:group group-id:harvest-update group-label:"Harvest update"
// dex:explanation text:"Return the updated Harvest record."
struct ReturnUpdatedRecord;

impl Step for ReturnUpdatedRecord {
    type Input = MutationResult<Option<ExpenseRecord>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateExpenseFlow {
    update: MutationStep<UpdateExpenseInput, HarvestUpdate<UpdateExpenseInput, ExpenseRecord>>,
    complete: ReturnUpdatedRecord,
}

impl UpdateExpenseFlow {
    fn new(
        operation: HarvestUpdate<UpdateExpenseInput, ExpenseRecord>,
    ) -> Result<Self, ValidationError> {
        let complete = ReturnUpdatedRecord;
        let config = MutationStepConfig::new(
            "UpdateExpense",
            StepAnnotations::new(
                "harvest-update",
                "Harvest update",
                "Update the selected Harvest expense.",
            ),
            operation,
            ConnectionRef::new("harvest", CONNECTION_NAME),
            |input: &UpdateExpenseInput| input.clone(),
            BTreeMap::from([("updated".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            update: new_update_expense_step(config)?,
            complete,
        })
    }
}

impl Flow for UpdateExpenseFlow {
    type StartInput = UpdateExpenseInput;

    fn flow_type(&self) -> &'static str {
        "RustHarvestUpdateExpense"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.update).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateExpenseFlow::new(client.update_expense())?)
}

#[test]
fn retries_and_returns_the_recorded_result() -> Result<(), Box<dyn Error>> {
    support::fixture::verify::<_, ExpenseRecord>("updateExpense", |client| {
        UpdateExpenseFlow::new(client.update_expense())
    })
}
