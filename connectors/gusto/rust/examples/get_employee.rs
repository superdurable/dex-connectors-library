// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_gusto::{
    Client, Employee, GetEmployeeInput, GetEmployeeOperation, new_get_employee_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "gusto";

// dex:group group-id:employees group-label:"Employees"
// dex:explanation text:"Return the selected employee identity and contact fields."
struct ReturnEmployee;

impl Step for ReturnEmployee {
    type Input = QueryResult<Option<Employee>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GetEmployeeFlow {
    query: QueryStep<GetEmployeeInput, GetEmployeeOperation>,
    complete: ReturnEmployee,
}

impl GetEmployeeFlow {
    fn new(operation: GetEmployeeOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEmployee;
        let config = QueryStepConfig::new(
            "GetEmployee",
            StepAnnotations::new(
                "employees",
                "Employees",
                "Read one employee in the company.",
            ),
            operation,
            ConnectionRef::new("gusto", CONNECTION_NAME),
            |input: &GetEmployeeInput| input.clone(),
            BTreeMap::from([("found".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_get_employee_step(config)?,
            complete,
        })
    }
}

impl Flow for GetEmployeeFlow {
    type StartInput = GetEmployeeInput;

    fn flow_type(&self) -> &'static str {
        "RustGustoGetEmployee"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(GetEmployeeFlow::new(client.get_employee())?)
}
#[test]
fn refreshes_and_retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::GustoFixture::new("GetEmployee")?;
    let client = fixture.client()?;
    let result: Employee = support::read_once(
        || GetEmployeeFlow::new(client.get_employee()),
        GetEmployeeInput {
            employee_id: "90a68db5-cb3a-4f64-bb60-c0a934ee7600".into(),
        },
    )?;
    let employee = result;
    assert_eq!(employee.employee_id, "90A68DB5-CB3A-4F64-BB60-C0A934EE7600");
    assert_eq!(employee.company_id, "7D61F73E-A18C-46A5-88E2-2BFA894657D7");
    assert_eq!(employee.first_name, " Ada ");
    assert_eq!(employee.last_name, "Lovelace");
    assert!(employee.email.is_empty());
    fixture.verify_renewal()?;
    Ok(())
}
