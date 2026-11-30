// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// GetContractInput selects a contract by its non-secret Deel ID.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct GetContractInput {
    /// ContractID is the ID shown in Deel Contracts or returned by the API.
    #[serde(rename = "contractId")]
    pub contract_id: String,
}

/// ContractStatus excludes worker, client, and compensation details.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ContractStatus {
    /// ID is the Deel contract ID.
    #[serde(rename = "id")]
    pub id: String,
    /// Type is Deel's contract type such as ongoing_time_based.
    #[serde(rename = "type")]
    pub contract_type: String,
    /// Status is the contract workflow state such as in_progress.
    #[serde(rename = "status")]
    pub status: String,
}

/// ListContractsInput selects one page of visible contracts.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ListContractsInput {
    /// AfterCursor is the previous page's opaque cursor; blank starts at the first page.
    #[serde(rename = "afterCursor", skip_serializing_if = "String::is_empty")]
    pub after_cursor: String,
    /// Limit is 1 through 100; zero uses Deel's default of 50.
    #[serde(rename = "limit", skip_serializing_if = "is_zero")]
    pub limit: i64,
}

/// ContractPage contains contract identities and workflow states without personal details.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ContractPage {
    /// Contracts is the current page, possibly empty.
    #[serde(rename = "contracts")]
    pub contracts: Vec<ContractStatus>,
    /// NextCursor is blank when Deel returns no continuation.
    #[serde(rename = "nextCursor")]
    pub next_cursor: String,
}

/// ListContractTasksInput selects tasks for one contract.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ListContractTasksInput {
    /// ContractID is the non-secret contract ID from Deel Contracts.
    #[serde(rename = "contractId")]
    pub contract_id: String,
}

/// ContractTask is a task identity and workflow status without amounts or attachments.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ContractTask {
    /// ID is the task's opaque provider ID.
    #[serde(rename = "id")]
    pub id: String,
    /// Status is the provider's task workflow status.
    #[serde(rename = "status")]
    pub status: String,
}

/// ContractTaskList is the list of tasks for one contract.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ContractTaskList {
    /// Tasks excludes amounts, descriptions, and attachments.
    #[serde(rename = "tasks")]
    pub tasks: Vec<ContractTask>,
}

/// ListContractAmendmentsInput selects one page of a contract's amendments.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ListContractAmendmentsInput {
    /// ContractID is the contract ID from Deel Contracts.
    #[serde(rename = "contractId")]
    pub contract_id: String,
    /// Cursor is the previous page's opaque cursor; blank starts at the first page.
    #[serde(rename = "cursor", skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// Limit is 1 through 100; zero uses Deel's default of 20.
    #[serde(rename = "limit", skip_serializing_if = "is_zero")]
    pub limit: i64,
}

/// ContractAmendment is an amendment identity and workflow state without compensation details.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ContractAmendment {
    /// ID is the amendment's provider ID.
    #[serde(rename = "id")]
    pub id: String,
    /// Status is the amendment workflow status.
    #[serde(rename = "status")]
    pub status: String,
    /// SignStatus is the signature workflow status.
    #[serde(rename = "signStatus")]
    pub sign_status: String,
}

/// ContractAmendmentPage is one bounded page of amendments.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ContractAmendmentPage {
    /// Amendments contains this page, possibly empty.
    #[serde(rename = "amendments")]
    pub amendments: Vec<ContractAmendment>,
    /// NextCursor is blank when there are no further pages.
    #[serde(rename = "nextCursor")]
    pub next_cursor: String,
}

/// ListTerminationReasonsInput selects one page of standard reasons.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ListTerminationReasonsInput {
    /// Cursor is the previous page's opaque cursor; blank starts at the first page.
    #[serde(rename = "cursor", skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// Limit is 1 through 100; zero uses Deel's default of 20.
    #[serde(rename = "limit", skip_serializing_if = "is_zero")]
    pub limit: i64,
}

/// TerminationReason is a provider-defined reason identifier and label.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct TerminationReason {
    /// ID is the reason's provider ID.
    #[serde(rename = "id")]
    pub id: String,
    /// Name is the reason label.
    #[serde(rename = "name")]
    pub name: String,
    /// Frequency is Deel's frequency category.
    #[serde(rename = "frequency")]
    pub frequency: String,
}

/// TerminationReasonPage is one page of standard reasons.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct TerminationReasonPage {
    /// Reasons contains this page, possibly empty.
    #[serde(rename = "reasons")]
    pub reasons: Vec<TerminationReason>,
    /// NextCursor is blank when there are no further pages.
    #[serde(rename = "nextCursor")]
    pub next_cursor: String,
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}
