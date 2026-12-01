// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, build_find_records_query, build_list_modified_records_query,
    coql::{is_record_id, require_api_name, validate_fields},
    generated_definitions,
    models::*,
    results,
    transport::{PROVIDER, failure},
};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    ValidationError,
};
use std::sync::Arc;

impl Client {
    /// Bind a typed Zoho CRM search.
    pub fn find_records(self: &Arc<Self>) -> FindRecordsOperation {
        FindRecordsOperation(self.clone())
    }

    /// Bind a record lookup by ID.
    pub fn get_record(self: &Arc<Self>) -> GetRecordOperation {
        GetRecordOperation(self.clone())
    }

    /// Bind a modified-records Query.
    pub fn list_modified_records(self: &Arc<Self>) -> ListModifiedRecordsOperation {
        ListModifiedRecordsOperation(self.clone())
    }

    /// Bind a module field metadata Query.
    pub fn list_module_fields(self: &Arc<Self>) -> ListModuleFieldsOperation {
        ListModuleFieldsOperation(self.clone())
    }
}

#[derive(Clone, Copy)]
struct ReadRequest<'a> {
    method: &'a str,
    path: &'a str,
    body: Option<&'a [u8]>,
    record_id: &'a str,
}

impl Client {
    fn read<O: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        request: ReadRequest<'_>,
        project: impl FnOnce(&[u8]) -> Option<(&'static str, O)>,
    ) -> QueryAttempt<O> {
        let response = self.exchange(call, request.method, request.path, request.body);
        let receipt = response.receipt(call, request.record_id);
        let is_get_record = operation == "getRecord";
        if let Some(kind) = response.failure {
            let problem = failure(operation, kind, "Zoho CRM request failed");
            if response.route.is_empty() {
                return QueryAttempt::retry(problem, response.retry_after);
            }
            let branch = if is_get_record && response.error.is_invalid_record_id() {
                "notFound"
            } else {
                response.route
            };
            return QueryAttempt::branch(branch, O::default(), receipt, Some(problem));
        }
        let Some((branch, output)) = project(&response.body) else {
            return QueryAttempt::branch(
                "invalidResponse",
                O::default(),
                receipt,
                Some(failure(
                    operation,
                    FailureKind::Protocol,
                    "Zoho CRM returned invalid data",
                )),
            );
        };
        let problem = if is_get_record && branch == "notFound" {
            Some(failure(
                operation,
                FailureKind::NotFound,
                "Zoho CRM returned no matching record",
            ))
        } else {
            None
        };
        QueryAttempt::branch(branch, output, receipt, problem)
    }
}

fn defect<O: Default>(operation: &str) -> QueryAttempt<O> {
    QueryAttempt::branch(
        "defect",
        O::default(),
        Receipt::default(),
        Some(failure(
            operation,
            FailureKind::Validation,
            "Invalid Zoho CRM query input",
        )),
    )
}

fn coql_body(query: String) -> Vec<u8> {
    serde_json::json!({ "select_query": query })
        .to_string()
        .into_bytes()
}

fn query_string(name: &str, value: &str) -> String {
    let mut parameters = form_urlencoded::Serializer::new(String::new());
    parameters.append_pair(name, value);
    parameters.finish()
}

/// Find records matching all typed COQL criteria.
pub struct FindRecordsOperation(Arc<Client>);

impl Query for FindRecordsOperation {
    type Input = FindRecordsInput;
    type Output = FindRecordsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::FindRecords::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let operation = "findRecords";
        let Ok(query) = build_find_records_query(input) else {
            return defect(operation);
        };
        let payload = coql_body(query);
        self.0.read(
            call,
            operation,
            ReadRequest {
                method: "POST",
                path: "/coql",
                body: Some(&payload),
                record_id: "",
            },
            |body| {
                results::find(input, body).map(|output| {
                    let branch = if output.records.is_empty() {
                        "notFound"
                    } else {
                        "found"
                    };
                    (branch, output)
                })
            },
        )
    }
}

/// Read one record by ID.
pub struct GetRecordOperation(Arc<Client>);

impl Query for GetRecordOperation {
    type Input = GetRecordInput;
    type Output = ZohoRecord;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetRecord::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let operation = "getRecord";
        if require_api_name(&input.module).is_err()
            || !is_record_id(&input.record_id)
            || validate_fields(&input.fields, 0, false).is_err()
        {
            return defect(operation);
        }
        let mut path = format!("/{}/{}", input.module, input.record_id);
        if !input.fields.is_empty() {
            path.push('?');
            path.push_str(&query_string("fields", &input.fields.join(",")));
        }
        self.0.read(
            call,
            operation,
            ReadRequest {
                method: "GET",
                path: &path,
                body: None,
                record_id: &input.record_id,
            },
            |body| {
                results::get(input, body).map(|record| match record {
                    Some(record) => ("found", record),
                    None => ("notFound", ZohoRecord::default()),
                })
            },
        )
    }
}

/// List modified records with a timestamp and record-ID watermark.
pub struct ListModifiedRecordsOperation(Arc<Client>);

impl Query for ListModifiedRecordsOperation {
    type Input = ListModifiedRecordsInput;
    type Output = ListModifiedRecordsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListModifiedRecords::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let operation = "listModifiedRecords";
        let Ok(query) = build_list_modified_records_query(input) else {
            return defect(operation);
        };
        let payload = coql_body(query);
        self.0.read(
            call,
            operation,
            ReadRequest {
                method: "POST",
                path: "/coql",
                body: Some(&payload),
                record_id: "",
            },
            |body| results::modified(input, body).map(|output| ("listed", output)),
        )
    }
}

/// Read a module's field metadata and picklist options.
pub struct ListModuleFieldsOperation(Arc<Client>);

impl Query for ListModuleFieldsOperation {
    type Input = ListModuleFieldsInput;
    type Output = ListModuleFieldsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListModuleFields::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let operation = "listModuleFields";
        if require_api_name(&input.module).is_err() {
            return defect(operation);
        }
        let path = format!("/settings/fields?{}", query_string("module", &input.module));
        self.0.read(
            call,
            operation,
            ReadRequest {
                method: "GET",
                path: &path,
                body: None,
                record_id: "",
            },
            |body| results::fields(input, body).map(|output| ("listed", output)),
        )
    }
}

/// Build a named Zoho CRM Step and wire its declared branches.
pub fn new_find_records_step<Input>(
    config: QueryStepConfig<Input, FindRecordsOperation>,
) -> Result<QueryStep<Input, FindRecordsOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new("Zoho CRM connection provider differs"));
    }
    QueryStep::new(config)
}

/// Build a named Zoho CRM Step and wire its declared branches.
pub fn new_get_record_step<Input>(
    config: QueryStepConfig<Input, GetRecordOperation>,
) -> Result<QueryStep<Input, GetRecordOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new("Zoho CRM connection provider differs"));
    }
    QueryStep::new(config)
}

/// Build a named Zoho CRM Step and wire its declared branches.
pub fn new_list_modified_records_step<Input>(
    config: QueryStepConfig<Input, ListModifiedRecordsOperation>,
) -> Result<QueryStep<Input, ListModifiedRecordsOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new("Zoho CRM connection provider differs"));
    }
    QueryStep::new(config)
}

/// Build a named Zoho CRM Step and wire its declared branches.
pub fn new_list_module_fields_step<Input>(
    config: QueryStepConfig<Input, ListModuleFieldsOperation>,
) -> Result<QueryStep<Input, ListModuleFieldsOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new("Zoho CRM connection provider differs"));
    }
    QueryStep::new(config)
}
