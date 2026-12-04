// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::AzureDevOpsFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read one Azure DevOps work item.
pub struct GetWorkItemOperation(pub(crate) Arc<Client>);
impl Query for GetWorkItemOperation {
    type Input = GetWorkItemInput;
    type Output = WorkItemMetadata;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetWorkItem::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getWorkItem",
            "found",
            work_item_path(&input.work_item_id),
            decode_work_item,
        )
    }
}
/// Bind a getWorkItem Step using its manifest retry policy and branch targets.
pub fn new_get_work_item_step<I>(
    config: QueryStepConfig<I, GetWorkItemOperation>,
) -> Result<QueryStep<I, GetWorkItemOperation>, ValidationError> {
    if config.connection.provider != "azure-devops" {
        return Err(ValidationError::new(
            "Azure DevOps connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// List a page of Azure DevOps projects.
pub struct ListProjectsOperation(pub(crate) Arc<Client>);
impl Query for ListProjectsOperation {
    type Input = ListProjectsInput;
    type Output = Projects;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListProjects::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listProjects",
            "listed",
            project_page(input),
            |fields| decode_projects(fields, input),
        )
    }
}
/// Bind a listProjects Step using its manifest retry policy and branch targets.
pub fn new_list_projects_step<I>(
    config: QueryStepConfig<I, ListProjectsOperation>,
) -> Result<QueryStep<I, ListProjectsOperation>, ValidationError> {
    if config.connection.provider != "azure-devops" {
        return Err(ValidationError::new(
            "Azure DevOps connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// Query work item IDs using WIQL.
pub struct QueryWorkItemsOperation(pub(crate) Arc<Client>);
impl Query for QueryWorkItemsOperation {
    type Input = QueryWorkItemsInput;
    type Output = WorkItemIDs;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryWorkItems::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "queryWorkItems",
            "listed",
            wiql_request(input),
            decode_ids,
        )
    }
}
/// Bind a queryWorkItems Step using its manifest retry policy and branch targets.
pub fn new_query_work_items_step<I>(
    config: QueryStepConfig<I, QueryWorkItemsOperation>,
) -> Result<QueryStep<I, QueryWorkItemsOperation>, ValidationError> {
    if config.connection.provider != "azure-devops" {
        return Err(ValidationError::new(
            "Azure DevOps connection provider differs",
        ));
    }
    QueryStep::new(config)
}
struct Request {
    path: String,
    body: Option<Vec<u8>>,
}
impl Request {
    fn get(path: String) -> Self {
        Self { path, body: None }
    }
}
fn work_item_path(id: &str) -> Result<Request, &'static str> {
    if !id.bytes().all(|c| c.is_ascii_digit()) || !id.parse::<i32>().is_ok_and(|value| value > 0) {
        return Err("work item ID must be a positive decimal identifier");
    }
    Ok(Request::get(format!(
        "/_apis/wit/workitems/{id}?api-version=7.1"
    )))
}
fn project_page(input: &ListProjectsInput) -> Result<Request, &'static str> {
    if !(1..=100).contains(&input.top) || input.skip < 0 {
        return Err("project page size or offset is invalid");
    }
    Ok(Request::get(format!(
        "/_apis/projects?%24skip={}&%24top={}&api-version=7.1",
        input.skip, input.top
    )))
}
fn wiql_request(input: &QueryWorkItemsInput) -> Result<Request, &'static str> {
    use std::fmt::Write;
    let query = input.wiql.trim();
    if matches!(input.project.as_str(), "" | "." | "..")
        || input.project.len() > 128
        || input.project.contains(['/', '?', '#', '\\', '\r', '\n'])
        || query.len() > 4096
        || !query.to_uppercase().starts_with("SELECT ")
        || !(1..=200).contains(&input.top)
    {
        return Err("project, WIQL SELECT query, or result limit is invalid");
    }
    let mut project = String::new();
    for byte in input.project.bytes() {
        if byte.is_ascii_alphanumeric() || b"-_.~$&+:=@".contains(&byte) {
            project.push(char::from(byte));
        } else {
            write!(project, "%{byte:02X}").expect("string formatting");
        }
    }
    Ok(Request {
        path: format!(
            "/{project}/_apis/wit/wiql?%24top={}&api-version=7.1",
            input.top
        ),
        body: Some(
            serde_json::to_vec(&serde_json::json!({"query":query}))
                .map_err(|_| "WIQL query cannot be encoded")?,
        ),
    })
}
fn positive_id(row: &AzureDevOpsFields) -> Option<i64> {
    row.optional::<i32>("id")
        .ok()?
        .filter(|&id| id > 0)
        .map(i64::from)
}
fn required_text(row: &AzureDevOpsFields, name: &str) -> Option<String> {
    row.optional::<String>(name).ok()?.filter(|s| !s.is_empty())
}
fn decode_work_item(root: AzureDevOpsFields) -> Option<WorkItemMetadata> {
    let fields: AzureDevOpsFields = root.optional("fields").ok()??;
    Some(WorkItemMetadata {
        id: positive_id(&root)?,
        title: required_text(&fields, "system.title")?,
        state: fields.optional("system.state").ok()?.unwrap_or_default(),
        work_item_type: fields
            .optional("system.workitemtype")
            .ok()?
            .unwrap_or_default(),
    })
}
fn decode_projects(root: AzureDevOpsFields, input: &ListProjectsInput) -> Option<Projects> {
    let rows: Vec<AzureDevOpsFields> = root.optional("value").ok()??;
    let projects = rows
        .into_iter()
        .map(|row| {
            Some(ProjectMetadata {
                id: required_text(&row, "id")?,
                name: required_text(&row, "name")?,
                state: row.optional("state").ok()?.unwrap_or_default(),
            })
        })
        .collect::<Option<_>>()?;
    Some(Projects {
        projects,
        top: input.top,
        skip: input.skip,
    })
}
fn decode_ids(root: AzureDevOpsFields) -> Option<WorkItemIDs> {
    if required_text(&root, "querytype")? != "flat" {
        return None;
    }
    let rows: Vec<AzureDevOpsFields> = root.optional("workitems").ok()??;
    Some(WorkItemIDs {
        ids: rows.iter().map(positive_id).collect::<Option<_>>()?,
    })
}
fn read<O: Default>(
    client: &Client,
    call: &Call<'_>,
    operation: &str,
    branch: &str,
    request: Result<Request, &'static str>,
    decode: impl FnOnce(AzureDevOpsFields) -> Option<O>,
) -> QueryAttempt<O> {
    let fail = |id, kind, message: &str| {
        QueryAttempt::branch(
            id,
            O::default(),
            Receipt::default(),
            Some(Failure::new(kind, "azure-devops", operation, message)),
        )
    };
    let retry = |kind, message, delay| {
        QueryAttempt::retry(
            Failure::new(kind, "azure-devops", operation, message),
            delay,
        )
    };
    let request = match request {
        Ok(request) => request,
        Err(message) => return fail("defect", FailureKind::Validation, message),
    };
    let token = match client.resolve_token(call) {
        Ok(key) => key,
        Err(message) => return fail("defect", FailureKind::Authentication, message),
    };
    let mut response = match client.send(&token, &request.path, request.body) {
        Ok(response) => response,
        Err(kind) => return retry(kind, "Azure DevOps request failed", 0.0),
    };
    let status = response.status();
    match status {
        408 | 429 | 500.. => {
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return if status == 429 {
                retry(
                    FailureKind::RateLimit,
                    "Azure DevOps rate limited the request",
                    delay,
                )
            } else {
                retry(
                    FailureKind::Availability,
                    "Azure DevOps is temporarily unavailable",
                    delay,
                )
            };
        }
        404 if operation == "getWorkItem" => {
            return fail(
                "notFound",
                FailureKind::NotFound,
                "Azure DevOps did not find the resource",
            );
        }
        200 => {}
        _ => {
            return fail(
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("Azure DevOps rejected HTTP {status}"),
            );
        }
    }
    let body = match providerhttp::read_bounded_body(&mut response, client.max_response_bytes) {
        Ok(body) => body,
        Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
            return fail(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "Azure DevOps response exceeded the configured limit",
            );
        }
        Err(_) => {
            return retry(
                FailureKind::Transport,
                "Azure DevOps response was interrupted",
                0.0,
            );
        }
    };
    if contains_access_token(&body, token.reveal())
        || contains_access_token(&body, &super::basic_password(token.reveal()))
    {
        return fail(
            "defect",
            FailureKind::Authentication,
            "Azure DevOps returned the connection credential",
        );
    }
    match serde_json::from_str(&String::from_utf8_lossy(&body))
        .ok()
        .and_then(decode)
    {
        Some(value) => QueryAttempt::branch(branch, value, Receipt::default(), None),
        None => fail(
            "invalidResponse",
            FailureKind::Protocol,
            "Azure DevOps returned invalid JSON",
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
