// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};
/// Read the ID, type, and status of one contract.
pub struct GetContractOperation(pub(crate) Arc<Client>);
impl Query for GetContractOperation {
    type Input = GetContractInput;
    type Output = ContractStatus;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetContract::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = contract_path(&input.contract_id, "");
        self.0
            .query(call, "getContract", path, true, "found", |wire| {
                decode_contract(wire, &input.contract_id)
            })
    }
}
/// Bind the getContract Query and its typed branch targets to a Deel Step.
pub fn new_get_contract_step<I>(
    config: QueryStepConfig<I, GetContractOperation>,
) -> Result<QueryStep<I, GetContractOperation>, ValidationError> {
    if config.connection.provider != "deel" {
        return Err(ValidationError::new("Deel provider differs"));
    }
    QueryStep::new(config)
}
/// Read one page of contract summaries.
pub struct ListContractsOperation(pub(crate) Arc<Client>);
impl Query for ListContractsOperation {
    type Input = ListContractsInput;
    type Output = ContractPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListContracts::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = page_path(
            "/contracts",
            "after_cursor",
            &input.after_cursor,
            input.limit,
        );
        self.0.query(
            call,
            "listContracts",
            path,
            false,
            "listed",
            decode_contract_page,
        )
    }
}
/// Bind the listContracts Query and its typed branch targets to a Deel Step.
pub fn new_list_contracts_step<I>(
    config: QueryStepConfig<I, ListContractsOperation>,
) -> Result<QueryStep<I, ListContractsOperation>, ValidationError> {
    if config.connection.provider != "deel" {
        return Err(ValidationError::new("Deel provider differs"));
    }
    QueryStep::new(config)
}
/// Read task identities and statuses for one contract.
pub struct ListContractTasksOperation(pub(crate) Arc<Client>);
impl Query for ListContractTasksOperation {
    type Input = ListContractTasksInput;
    type Output = ContractTaskList;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListContractTasks::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = contract_path(&input.contract_id, "/tasks");
        self.0.query(
            call,
            "listContractTasks",
            path,
            true,
            "listed",
            decode_contract_task_list,
        )
    }
}
/// Bind the listContractTasks Query and its typed branch targets to a Deel Step.
pub fn new_list_contract_tasks_step<I>(
    config: QueryStepConfig<I, ListContractTasksOperation>,
) -> Result<QueryStep<I, ListContractTasksOperation>, ValidationError> {
    if config.connection.provider != "deel" {
        return Err(ValidationError::new("Deel provider differs"));
    }
    QueryStep::new(config)
}
/// Read one page of amendment workflow states.
pub struct ListContractAmendmentsOperation(pub(crate) Arc<Client>);
impl Query for ListContractAmendmentsOperation {
    type Input = ListContractAmendmentsInput;
    type Output = ContractAmendmentPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListContractAmendments::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = contract_path(&input.contract_id, "/amendments")
            .and_then(|path| page_path(&path, "cursor", &input.cursor, input.limit));
        self.0.query(
            call,
            "listContractAmendments",
            path,
            true,
            "listed",
            decode_contract_amendment_page,
        )
    }
}
/// Bind the listContractAmendments Query and its typed branch targets to a Deel Step.
pub fn new_list_contract_amendments_step<I>(
    config: QueryStepConfig<I, ListContractAmendmentsOperation>,
) -> Result<QueryStep<I, ListContractAmendmentsOperation>, ValidationError> {
    if config.connection.provider != "deel" {
        return Err(ValidationError::new("Deel provider differs"));
    }
    QueryStep::new(config)
}
/// Read one page of termination reason labels.
pub struct ListTerminationReasonsOperation(pub(crate) Arc<Client>);
impl Query for ListTerminationReasonsOperation {
    type Input = ListTerminationReasonsInput;
    type Output = TerminationReasonPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListTerminationReasons::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = page_path(
            "/contracts/termination-reasons",
            "cursor",
            &input.cursor,
            input.limit,
        );
        self.0.query(
            call,
            "listTerminationReasons",
            path,
            false,
            "listed",
            decode_termination_reason_page,
        )
    }
}
/// Bind the listTerminationReasons Query and its typed branch targets to a Deel Step.
pub fn new_list_termination_reasons_step<I>(
    config: QueryStepConfig<I, ListTerminationReasonsOperation>,
) -> Result<QueryStep<I, ListTerminationReasonsOperation>, ValidationError> {
    if config.connection.provider != "deel" {
        return Err(ValidationError::new("Deel provider differs"));
    }
    QueryStep::new(config)
}

impl Client {
    fn query<O: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: Option<String>,
        has_not_found: bool,
        success: &str,
        decode: impl FnOnce(&ProviderFields) -> Option<O>,
    ) -> QueryAttempt<O> {
        let failure = |kind, message| Failure::new(kind, "deel", operation, message);
        let branch = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                O::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, delay| QueryAttempt::retry(failure(kind, "Deel request failed"), delay);
        let Some(path) = path else {
            return branch(
                "defect",
                FailureKind::Validation,
                "Invalid Deel query input",
            );
        };
        let mut response = match self.read(call, &path) {
            Ok(response) => response,
            Err(FailureKind::Authentication) => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Deel credentials",
                );
            }
            Err(kind) => return retry(kind, 0.0),
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match status {
            429 => return retry(FailureKind::RateLimit, delay),
            408 | 500.. => return retry(FailureKind::Availability, delay),
            404 if has_not_found => {
                return branch(
                    "notFound",
                    FailureKind::NotFound,
                    "Deel did not expose the contract",
                );
            }
            200 => {}
            _ => {
                return branch(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "Deel rejected the request",
                );
            }
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return branch(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Deel response exceeded the configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        let wire = serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(&body));
        match wire.ok().as_ref().and_then(decode) {
            Some(output) => QueryAttempt::branch(success, output, Receipt::default(), None),
            None => branch(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Deel contract response",
            ),
        }
    }
}

fn valid_id(id: &str) -> bool {
    !id.is_empty()
        && id.len() <= 128
        && id
            .bytes()
            .all(|c| c.is_ascii_alphanumeric() || c == b'-' || c == b'_')
}
fn contract_path(id: &str, suffix: &str) -> Option<String> {
    valid_id(id).then(|| format!("/contracts/{id}{suffix}"))
}
fn valid_cursor(cursor: &str) -> bool {
    cursor.len() <= 4096 && !cursor.contains(['\0', '\r', '\n'])
}
fn page_path(path: &str, key: &str, cursor: &str, limit: i64) -> Option<String> {
    if !valid_cursor(cursor) || !(0..=100).contains(&limit) {
        return None;
    }
    let mut parameters = BTreeMap::new();
    if !cursor.is_empty() {
        parameters.insert(key.to_owned(), vec![cursor.into()]);
    }
    if limit != 0 {
        parameters.insert("limit".into(), vec![limit.to_string()]);
    }
    if parameters.is_empty() {
        Some(path.into())
    } else {
        Some(format!(
            "{path}?{}",
            providerhttp::encode_query_values(&parameters)
        ))
    }
}

fn decode_contract(wire: &ProviderFields, expected: &str) -> Option<ContractStatus> {
    let data: ProviderFields = wire.value("data")?;
    let result = contract_summary(&data)?;
    (result.id == expected).then_some(result)
}
fn contract_summary(data: &ProviderFields) -> Option<ContractStatus> {
    let id = data.required("id")?;
    if !valid_id(&id) {
        return None;
    }
    Some(ContractStatus {
        id,
        contract_type: data.required("type")?,
        status: data.required("status")?,
    })
}

fn decode_contract_page(wire: &ProviderFields) -> Option<ContractPage> {
    let contracts = wire.rows("data", 100, contract_summary)?;
    let page: Option<ProviderFields> = wire.optional("page")?;
    let next_cursor = page.unwrap_or_default().text("cursor")?;
    valid_cursor(&next_cursor).then_some(ContractPage {
        contracts,
        next_cursor,
    })
}

fn decode_contract_task_list(wire: &ProviderFields) -> Option<ContractTaskList> {
    let tasks = wire.rows("data", 1000, |row| {
        Some(ContractTask {
            id: row.required("id")?,
            status: row.required("status")?,
        })
    })?;
    Some(ContractTaskList { tasks })
}

fn decode_contract_amendment_page(wire: &ProviderFields) -> Option<ContractAmendmentPage> {
    let amendments = wire.rows("data", 100, |row| {
        Some(ContractAmendment {
            id: row.required("id")?,
            status: row.required("status")?,
            sign_status: row.text("sign_status")?,
        })
    })?;
    Some(ContractAmendmentPage {
        amendments,
        next_cursor: next_cursor(wire, "cursor")?,
    })
}

fn decode_termination_reason_page(wire: &ProviderFields) -> Option<TerminationReasonPage> {
    let reasons = wire.rows("data", 100, |row| {
        Some(TerminationReason {
            id: row.required("id")?,
            name: row.required("name")?,
            frequency: row.text("frequency")?,
        })
    })?;
    Some(TerminationReasonPage {
        reasons,
        next_cursor: next_cursor(wire, "next_cursor")?,
    })
}

fn next_cursor(wire: &ProviderFields, key: &str) -> Option<String> {
    let cursor = wire.text(key)?;
    let has_more = wire.optional::<bool>("has_more")?.unwrap_or_default();
    if !valid_cursor(&cursor) || (has_more && cursor.is_empty()) {
        return None;
    }
    Some(if has_more { cursor } else { String::new() })
}
