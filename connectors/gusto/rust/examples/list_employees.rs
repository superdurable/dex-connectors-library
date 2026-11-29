// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_gusto::{
    Client, EmployeesPage, ListEmployeesInput, ListEmployeesOperation, new_list_employees_step,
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
struct ReturnEmployeesPage;

impl Step for ReturnEmployeesPage {
    type Input = QueryResult<Option<EmployeesPage>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct ListEmployeesFlow {
    query: QueryStep<ListEmployeesInput, ListEmployeesOperation>,
    complete: ReturnEmployeesPage,
}

impl ListEmployeesFlow {
    fn new(operation: ListEmployeesOperation) -> Result<Self, ValidationError> {
        let complete = ReturnEmployeesPage;
        let config = QueryStepConfig::new(
            "ListEmployees",
            StepAnnotations::new(
                "employees",
                "Employees",
                "Read one page of employees in the company.",
            ),
            operation,
            ConnectionRef::new("gusto", CONNECTION_NAME),
            |input: &ListEmployeesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_list_employees_step(config)?,
            complete,
        })
    }
}

impl Flow for ListEmployeesFlow {
    type StartInput = ListEmployeesInput;

    fn flow_type(&self) -> &'static str {
        "RustGustoListEmployees"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListEmployeesFlow::new(client.list_employees())?)
}
#[test]
fn refreshes_and_retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::GustoFixture::new("ListEmployees")?;
    let client = fixture.client()?;
    let result: EmployeesPage = support::read_once(
        || ListEmployeesFlow::new(client.list_employees()),
        ListEmployeesInput {
            company_id: "7d61f73e-a18c-46a5-88e2-2bfa894657d7".into(),
            page: 2,
            per_page: 100,
        },
    )?;
    assert_eq!(result.employees.len(), 1);
    let employee = &result.employees[0];
    assert_eq!(employee.employee_id, "90A68DB5-CB3A-4F64-BB60-C0A934EE7600");
    assert_eq!(employee.company_id, "7D61F73E-A18C-46A5-88E2-2BFA894657D7");
    assert_eq!(employee.first_name, " Ada ");
    assert_eq!(employee.last_name, "Lovelace");
    assert!(employee.email.is_empty());
    fixture.verify_renewal()?;
    Ok(())
}
