// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::provider_fields::GustoFields;
use serde::{Deserialize, Serialize};

/// Identifies one employee in the authorized company.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetEmployeeInput {
    /// Employee UUID from the employee list or webhook.
    pub employee_id: String,
}

/// Selects one page of employees for an authorized company.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListEmployeesInput {
    /// Gusto company UUID.
    pub company_id: String,
    /// Positive one-based page number.
    pub page: i64,
    /// Maximum requested employees per page, from 1 to 100.
    pub per_page: i64,
}

/// Selected identity and contact fields for one employee.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Employee {
    /// Employee UUID with the casing supplied by Gusto.
    pub employee_id: String,
    /// Given name as supplied by Gusto.
    pub first_name: String,
    /// Family name as supplied by Gusto.
    pub last_name: String,
    /// Personal email, or an empty string when absent.
    pub email: String,
    /// UUID of the employing company.
    pub company_id: String,
}

/// Employees from one page in provider order.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct EmployeesPage {
    /// Employees on this page, possibly empty.
    pub employees: Vec<Employee>,
}

pub(super) fn valid_uuid(value: &str) -> bool {
    value.len() == 36
        && value.bytes().enumerate().all(|(index, byte)| match index {
            8 | 13 | 18 | 23 => byte == b'-',
            _ => byte.is_ascii_hexdigit(),
        })
}
fn read_fields(fields: GustoFields) -> Option<Employee> {
    let employee_id: String = fields.optional("uuid").ok()??;
    let company_id: String = fields.optional("company_uuid").ok()??;
    let first_name: String = fields.optional("first_name").ok()??;
    let last_name: String = fields.optional("last_name").ok()??;
    let email = fields.optional("email").ok()?.unwrap_or_default();
    if !valid_uuid(&employee_id)
        || !valid_uuid(&company_id)
        || first_name.trim().is_empty()
        || last_name.trim().is_empty()
    {
        return None;
    }
    Some(Employee {
        employee_id,
        company_id,
        first_name,
        last_name,
        email,
    })
}
pub(super) fn read_employee(body: &[u8], input: &GetEmployeeInput) -> Option<Employee> {
    let fields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let employee = read_fields(fields)?;
    employee
        .employee_id
        .eq_ignore_ascii_case(&input.employee_id)
        .then_some(employee)
}
pub(super) fn read_page(body: &[u8], company_id: &str) -> Option<EmployeesPage> {
    let rows: Vec<GustoFields> = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    if rows.len() > 100 {
        return None;
    }
    let mut employees = Vec::with_capacity(rows.len());
    for row in rows {
        let employee = read_fields(row)?;
        if !employee.company_id.eq_ignore_ascii_case(company_id) {
            return None;
        }
        employees.push(employee);
    }
    Some(EmployeesPage { employees })
}
