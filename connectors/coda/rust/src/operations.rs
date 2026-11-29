// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::CodaFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use serde_json::value::RawValue;
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};

/// List one page of accessible documents.
pub struct ListDocsOperation(pub(crate) Arc<Client>);
impl Query for ListDocsOperation {
    type Input = ListDocsInput;
    type Output = DocsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListDocs::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listDocs",
            "listed",
            list_docs_path(input),
            decode_docs_page,
        )
    }
}
/// Bind a listDocs Step using its manifest retry policy and branch targets.
pub fn new_list_docs_step<I>(
    config: QueryStepConfig<I, ListDocsOperation>,
) -> Result<QueryStep<I, ListDocsOperation>, ValidationError> {
    if config.connection.provider != "coda" {
        return Err(ValidationError::new("Coda connection provider differs"));
    }
    QueryStep::new(config)
}
/// Read one document identity.
pub struct GetDocOperation(pub(crate) Arc<Client>);
impl Query for GetDocOperation {
    type Input = GetDocInput;
    type Output = Doc;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetDoc::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getDoc",
            "found",
            get_doc_path(input),
            decode_doc,
        )
    }
}
/// Bind a getDoc Step using its manifest retry policy and branch targets.
pub fn new_get_doc_step<I>(
    config: QueryStepConfig<I, GetDocOperation>,
) -> Result<QueryStep<I, GetDocOperation>, ValidationError> {
    if config.connection.provider != "coda" {
        return Err(ValidationError::new("Coda connection provider differs"));
    }
    QueryStep::new(config)
}
/// List one page of tables in a document.
pub struct ListTablesOperation(pub(crate) Arc<Client>);
impl Query for ListTablesOperation {
    type Input = ListTablesInput;
    type Output = TablesPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListTables::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listTables",
            "listed",
            list_tables_path(input),
            decode_tables_page,
        )
    }
}
/// Bind a listTables Step using its manifest retry policy and branch targets.
pub fn new_list_tables_step<I>(
    config: QueryStepConfig<I, ListTablesOperation>,
) -> Result<QueryStep<I, ListTablesOperation>, ValidationError> {
    if config.connection.provider != "coda" {
        return Err(ValidationError::new("Coda connection provider differs"));
    }
    QueryStep::new(config)
}
/// Read one table identity.
pub struct GetTableOperation(pub(crate) Arc<Client>);
impl Query for GetTableOperation {
    type Input = GetTableInput;
    type Output = Table;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTable::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getTable",
            "found",
            get_table_path(input),
            decode_table,
        )
    }
}
/// Bind a getTable Step using its manifest retry policy and branch targets.
pub fn new_get_table_step<I>(
    config: QueryStepConfig<I, GetTableOperation>,
) -> Result<QueryStep<I, GetTableOperation>, ValidationError> {
    if config.connection.provider != "coda" {
        return Err(ValidationError::new("Coda connection provider differs"));
    }
    QueryStep::new(config)
}
/// List one page of table columns.
pub struct ListColumnsOperation(pub(crate) Arc<Client>);
impl Query for ListColumnsOperation {
    type Input = ListColumnsInput;
    type Output = ColumnsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListColumns::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listColumns",
            "listed",
            list_columns_path(input),
            decode_columns_page,
        )
    }
}
/// Bind a listColumns Step using its manifest retry policy and branch targets.
pub fn new_list_columns_step<I>(
    config: QueryStepConfig<I, ListColumnsOperation>,
) -> Result<QueryStep<I, ListColumnsOperation>, ValidationError> {
    if config.connection.provider != "coda" {
        return Err(ValidationError::new("Coda connection provider differs"));
    }
    QueryStep::new(config)
}
/// Read one page of table rows.
pub struct ListRowsOperation(pub(crate) Arc<Client>);
impl Query for ListRowsOperation {
    type Input = ListRowsInput;
    type Output = ListRowsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListRows::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listRows",
            "listed",
            list_rows_path(input),
            decode_list_rows_output,
        )
    }
}
/// Bind a listRows Step using its manifest retry policy and branch targets.
pub fn new_list_rows_step<I>(
    config: QueryStepConfig<I, ListRowsOperation>,
) -> Result<QueryStep<I, ListRowsOperation>, ValidationError> {
    if config.connection.provider != "coda" {
        return Err(ValidationError::new("Coda connection provider differs"));
    }
    QueryStep::new(config)
}
/// Read one table row.
pub struct GetRowOperation(pub(crate) Arc<Client>);
impl Query for GetRowOperation {
    type Input = GetRowInput;
    type Output = GetRowOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetRow::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getRow",
            "found",
            get_row_path(input),
            decode_get_row_output,
        )
    }
}
/// Bind a getRow Step using its manifest retry policy and branch targets.
pub fn new_get_row_step<I>(
    config: QueryStepConfig<I, GetRowOperation>,
) -> Result<QueryStep<I, GetRowOperation>, ValidationError> {
    if config.connection.provider != "coda" {
        return Err(ValidationError::new("Coda connection provider differs"));
    }
    QueryStep::new(config)
}
fn valid_id(id: &str) -> bool {
    !id.is_empty()
        && id
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
}
fn pagination(limit: i64, token: &str, metadata: bool) -> Result<String, &'static str> {
    if !(0..=500).contains(&limit) || (metadata && token.len() > 2048) {
        return Err(if metadata {
            "limit or pageToken is invalid"
        } else {
            "invalid doc, table, or limit"
        });
    }
    let mut query = form_urlencoded::Serializer::new(String::new());
    if limit > 0 {
        query.append_pair("limit", &limit.to_string());
    }
    if !token.is_empty() {
        query.append_pair("pageToken", token);
    }
    let encoded = query.finish().replace('*', "%2A").replace("%7E", "~");
    Ok(if encoded.is_empty() {
        encoded
    } else {
        format!("?{encoded}")
    })
}
fn list_docs_path(input: &ListDocsInput) -> Result<String, &'static str> {
    Ok(format!(
        "/docs{}",
        pagination(input.limit, &input.page_token, true)?
    ))
}
fn get_doc_path(input: &GetDocInput) -> Result<String, &'static str> {
    if !valid_id(&input.doc_id) {
        return Err("docId is invalid");
    }
    Ok(format!("/docs/{}", input.doc_id))
}
fn list_tables_path(input: &ListTablesInput) -> Result<String, &'static str> {
    if !valid_id(&input.doc_id) {
        return Err("docId is invalid");
    }
    Ok(format!(
        "/docs/{}/tables{}",
        input.doc_id,
        pagination(input.limit, &input.page_token, true)?
    ))
}
fn get_table_path(input: &GetTableInput) -> Result<String, &'static str> {
    if !valid_id(&input.doc_id) || !valid_id(&input.table_id) {
        return Err("docId or tableId is invalid");
    }
    Ok(format!("/docs/{}/tables/{}", input.doc_id, input.table_id))
}
fn list_columns_path(input: &ListColumnsInput) -> Result<String, &'static str> {
    if !valid_id(&input.doc_id) || !valid_id(&input.table_id) {
        return Err("docId or tableId is invalid");
    }
    Ok(format!(
        "/docs/{}/tables/{}/columns{}",
        input.doc_id,
        input.table_id,
        pagination(input.limit, &input.page_token, true)?
    ))
}
fn list_rows_path(input: &ListRowsInput) -> Result<String, &'static str> {
    if !valid_id(&input.doc_id) || !valid_id(&input.table_id) {
        return Err("invalid doc, table, or limit");
    }
    Ok(format!(
        "/docs/{}/tables/{}/rows{}",
        input.doc_id,
        input.table_id,
        pagination(input.limit, &input.page_token, false)?
    ))
}
fn get_row_path(input: &GetRowInput) -> Result<String, &'static str> {
    if !valid_id(&input.doc_id) || !valid_id(&input.table_id) || !valid_id(&input.row_id) {
        return Err("doc, table, and row IDs are required");
    }
    Ok(format!(
        "/docs/{}/tables/{}/rows/{}",
        input.doc_id, input.table_id, input.row_id
    ))
}
fn identity<T>(row: &CodaFields, create: impl Fn(String, String) -> T) -> Option<T> {
    let id: String = row.optional("id").ok()??;
    let name: String = row.optional("name").ok()??;
    if id.is_empty() || name.is_empty() {
        return None;
    }
    Some(create(id, name))
}
fn page<T>(raw: &RawValue, create: fn(String, String) -> T) -> Option<(Vec<T>, String)> {
    let root: CodaFields = serde_json::from_str(raw.get()).ok()?;
    let rows: Vec<CodaFields> = root.optional("items").ok()??;
    let items = rows
        .iter()
        .map(|row| identity(row, create))
        .collect::<Option<_>>()?;
    Some((
        items,
        root.optional("nextpagetoken").ok()?.unwrap_or_default(),
    ))
}
fn decode_docs_page(raw: &RawValue) -> Option<DocsPage> {
    let (items, next_page_token) = page(raw, |id, name| Doc { id, name })?;
    Some(DocsPage {
        items,
        next_page_token,
    })
}
fn decode_doc(raw: &RawValue) -> Option<Doc> {
    identity(&serde_json::from_str(raw.get()).ok()?, |id, name| Doc {
        id,
        name,
    })
}
fn decode_tables_page(raw: &RawValue) -> Option<TablesPage> {
    let (items, next_page_token) = page(raw, |id, name| Table { id, name })?;
    Some(TablesPage {
        items,
        next_page_token,
    })
}
fn decode_table(raw: &RawValue) -> Option<Table> {
    identity(&serde_json::from_str(raw.get()).ok()?, |id, name| Table {
        id,
        name,
    })
}
fn decode_columns_page(raw: &RawValue) -> Option<ColumnsPage> {
    let (items, next_page_token) = page(raw, |id, name| Column { id, name })?;
    Some(ColumnsPage {
        items,
        next_page_token,
    })
}
fn decode_list_rows_output(raw: &RawValue) -> Option<ListRowsOutput> {
    let root: BTreeMap<String, &RawValue> = serde_json::from_str(raw.get()).ok()?;
    serde_json::from_str::<Vec<&RawValue>>(root.get("items")?.get()).ok()?;
    Some(ListRowsOutput {
        data: Some(raw.to_owned()),
    })
}
fn decode_get_row_output(raw: &RawValue) -> Option<GetRowOutput> {
    let root: BTreeMap<String, &RawValue> = serde_json::from_str(raw.get()).ok()?;
    if serde_json::from_str::<String>(root.get("id")?.get())
        .ok()?
        .is_empty()
    {
        return None;
    }
    Some(GetRowOutput {
        data: Some(raw.to_owned()),
    })
}
fn read<O: Default>(
    client: &Client,
    call: &Call<'_>,
    operation: &str,
    branch: &str,
    path: Result<String, &'static str>,
    decode: fn(&RawValue) -> Option<O>,
) -> QueryAttempt<O> {
    let fail = |id, kind, message: &str| {
        QueryAttempt::branch(
            id,
            O::default(),
            Receipt::default(),
            Some(Failure::new(kind, "coda", operation, message)),
        )
    };
    let retry = |kind, message, delay| {
        QueryAttempt::retry(Failure::new(kind, "coda", operation, message), delay)
    };
    let path = match path {
        Ok(path) => path,
        Err(message) => return fail("defect", FailureKind::Validation, message),
    };
    let token = match client.resolve_token(call) {
        Ok(key) => key,
        Err(message) => return fail("defect", FailureKind::Authentication, message),
    };
    let mut response = match client.send(&token, &path) {
        Ok(response) => response,
        Err(kind) => return retry(kind, "provider request failed", 0.0),
    };
    let status = response.status();
    match status {
        408 | 409 | 429 | 500.. => {
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return if status == 429 {
                retry(FailureKind::RateLimit, "provider rate limit", delay)
            } else {
                retry(
                    FailureKind::Availability,
                    "provider temporarily unavailable",
                    delay,
                )
            };
        }
        404 if !matches!(operation, "listDocs" | "listRows") => {
            return fail(
                "notFound",
                FailureKind::NotFound,
                "provider resource was not found",
            );
        }
        401 => {
            return fail(
                "providerRejected",
                FailureKind::Authentication,
                "provider rejected the API token",
            );
        }
        403 => {
            return fail(
                "providerRejected",
                FailureKind::Authorization,
                "provider denied the request",
            );
        }
        400 | 422 => {
            return fail(
                "providerRejected",
                FailureKind::Validation,
                &format!("provider rejected the request with HTTP {status}"),
            );
        }
        200 => {}
        _ => {
            return fail(
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("provider rejected HTTP {status}"),
            );
        }
    }
    let body = match providerhttp::read_bounded_body(&mut response, client.max_response_bytes) {
        Ok(body) => body,
        Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
            return fail(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "provider response exceeded configured limit",
            );
        }
        Err(_) => {
            return retry(
                FailureKind::Availability,
                "provider response was interrupted",
                0.0,
            );
        }
    };
    let document = String::from_utf8_lossy(&body);
    let raw = match serde_json::from_str::<&RawValue>(&document) {
        Ok(raw) => raw,
        Err(_) => {
            return fail(
                "invalidResponse",
                FailureKind::Protocol,
                "provider returned malformed JSON",
            );
        }
    };
    if contains_access_token(&body, token.reveal()) {
        return fail(
            "defect",
            FailureKind::Authentication,
            "provider returned the connection credential",
        );
    }
    match decode(raw) {
        Some(value) => QueryAttempt::branch(branch, value, Receipt::default(), None),
        None => fail(
            "invalidResponse",
            FailureKind::Protocol,
            "provider returned unusable JSON",
        ),
    }
}
fn contains_access_token(mut body: &[u8], token: &str) -> bool {
    if body
        .windows(token.len())
        .any(|window| window == token.as_bytes())
    {
        return true;
    }
    if !body.contains(&b'\\') {
        return false;
    }
    while let Some(start) = body.iter().position(|&byte| byte == b'"') {
        let mut strings =
            serde_json::Deserializer::from_slice(&body[start..]).into_iter::<String>();
        let Some(Ok(value)) = strings.next() else {
            return false;
        };
        if value.contains(token) {
            return true;
        }
        body = &body[start + strings.byte_offset()..];
    }
    false
}
