// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use serde::de::DeserializeOwned;
use std::{sync::Arc, time::SystemTime};

const LEAD_FIELDS: &str = "id,created_time,form_id,ad_id";

/// Read the identity of one lead without form answers.
pub struct GetLeadOperation(pub(crate) Arc<Client>);
impl Query for GetLeadOperation {
    type Input = GetLeadInput;
    type Output = LeadMetadata;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetLead::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read_graph(
            call,
            "getLead",
            "found",
            valid_id(&input.lead_id).then(|| {
                format!(
                    "/{}?fields=id%2Ccreated_time%2Cform_id%2Cad_id",
                    input.lead_id
                )
            }),
            lead,
        )
    }
}
/// Bind the getLead query to a Facebook Lead Ads connection and its branch targets.
pub fn new_get_lead_step<I>(
    config: QueryStepConfig<I, GetLeadOperation>,
) -> Result<QueryStep<I, GetLeadOperation>, ValidationError> {
    if config.connection.provider != "facebook-lead-ads" {
        return Err(ValidationError::new(
            "Facebook Lead Ads connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// List one page of form identities for a Facebook Page.
pub struct ListLeadFormsOperation(pub(crate) Arc<Client>);
impl Query for ListLeadFormsOperation {
    type Input = ListLeadFormsInput;
    type Output = LeadFormsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListLeadForms::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read_graph(
            call,
            "listLeadForms",
            "listed",
            page_path(
                &input.page_id,
                &input.after,
                "leadgen_forms",
                "id,name,status",
            ),
            forms,
        )
    }
}
/// Bind the listLeadForms query to a Facebook Lead Ads connection and its branch targets.
pub fn new_list_lead_forms_step<I>(
    config: QueryStepConfig<I, ListLeadFormsOperation>,
) -> Result<QueryStep<I, ListLeadFormsOperation>, ValidationError> {
    if config.connection.provider != "facebook-lead-ads" {
        return Err(ValidationError::new(
            "Facebook Lead Ads connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// List one page of lead identities for a form.
pub struct ListLeadsOperation(pub(crate) Arc<Client>);
impl Query for ListLeadsOperation {
    type Input = ListLeadsInput;
    type Output = LeadsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListLeads::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read_graph(
            call,
            "listLeads",
            "listed",
            page_path(&input.form_id, &input.after, "leads", LEAD_FIELDS),
            |root| leads(root, &input.form_id),
        )
    }
}
/// Bind the listLeads query to a Facebook Lead Ads connection and its branch targets.
pub fn new_list_leads_step<I>(
    config: QueryStepConfig<I, ListLeadsOperation>,
) -> Result<QueryStep<I, ListLeadsOperation>, ValidationError> {
    if config.connection.provider != "facebook-lead-ads" {
        return Err(ValidationError::new(
            "Facebook Lead Ads connection provider differs",
        ));
    }
    QueryStep::new(config)
}

impl Client {
    fn read_graph<O: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        success: &str,
        path: Option<String>,
        project: impl FnOnce(&ProviderFields) -> Option<O>,
    ) -> QueryAttempt<O> {
        let failure = |kind, message| Failure::new(kind, "facebook-lead-ads", operation, message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                O::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, delay| {
            QueryAttempt::retry(failure(kind, "Graph request must be retried"), delay)
        };
        let Some(path) = path else {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid FacebookLeadAds resource or cursor",
            );
        };
        let token = match self.credentials.resolve(call) {
            Ok(token) if providerhttp::is_header_safe_credential(token.reveal()) => token,
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "FacebookLeadAds credential unavailable or unsafe",
                );
            }
        };
        let request =
            providerhttp::ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Bearer {}", token.reveal()))
                .header("User-Agent", "Dex Connector (https://superdurable.io)");
        let mut response = match self.http.send_traced(&request) {
            Ok(reply) => reply,
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes);
        if body
            .as_ref()
            .is_ok_and(|bytes| contains_access_token(bytes, token.reveal()))
        {
            return failed(
                "defect",
                FailureKind::Authentication,
                "Graph response included a credential",
            );
        }
        if status == 429 {
            return retry(FailureKind::RateLimit, delay);
        }
        if status == 408 || status >= 500 {
            return retry(FailureKind::Availability, delay);
        }
        if status >= 400
            && let Some(kind) = body.as_ref().ok().and_then(|bytes| graph_retry_kind(bytes))
        {
            return retry(kind, delay);
        }
        if status == 404 {
            return failed(
                "notFound",
                FailureKind::NotFound,
                "FacebookLeadAds resource was not found",
            );
        }
        if status != 200 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Meta rejected the HTTP request",
            );
        }
        let body = match body {
            Ok(bytes) => bytes,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Graph response exceeded the configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        match serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(&body))
            .ok()
            .and_then(|fields| project(&fields))
        {
            Some(output) => QueryAttempt::branch(success, output, Receipt::default(), None),
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Meta returned invalid metadata",
            ),
        }
    }
}

fn valid_id(id: &str) -> bool {
    (1..=40).contains(&id.len()) && id.bytes().all(|b| b.is_ascii_digit())
}

fn page_path(id: &str, after: &str, edge: &str, fields: &str) -> Option<String> {
    if !valid_id(id) || after.len() > 4096 || after.contains(['\r', '\n', '\0']) {
        return None;
    }
    let mut query = form_urlencoded::Serializer::new(String::new());
    if !after.is_empty() {
        query.append_pair("after", after);
    }
    query
        .append_pair("fields", fields)
        .append_pair("limit", "100");
    Some(format!(
        "/{id}/{edge}?{}",
        query.finish().replace('*', "%2A").replace("%7E", "~")
    ))
}
fn page_rows(root: &ProviderFields) -> Option<(Vec<ProviderFields>, String)> {
    let rows: Vec<ProviderFields> = required(root, "data")?;
    let paging = optional(root, "paging")?;
    let cursors = optional(&paging, "cursors")?;
    let after: String = optional(&cursors, "after")?;
    (rows.len() <= 100 && after.len() <= 4096).then_some((rows, after))
}
fn lead(row: &ProviderFields) -> Option<LeadMetadata> {
    let id: String = required(row, "id")?;
    let form_id: String = required(row, "form_id")?;
    let ad_id: String = optional(row, "ad_id")?;
    let created_time: String = required(row, "created_time")?;
    (valid_id(&id)
        && valid_id(&form_id)
        && (ad_id.is_empty() || valid_id(&ad_id))
        && !created_time.is_empty())
    .then_some(LeadMetadata {
        id,
        form_id,
        ad_id,
        created_time,
    })
}
fn leads(root: &ProviderFields, form_id: &str) -> Option<LeadsPage> {
    let (rows, next_cursor) = page_rows(root)?;
    let mut leads = Vec::with_capacity(rows.len());
    for row in rows {
        let item = lead(&row)?;
        if item.form_id != form_id {
            return None;
        }
        leads.push(item);
    }
    Some(LeadsPage { leads, next_cursor })
}
fn forms(root: &ProviderFields) -> Option<LeadFormsPage> {
    let (rows, next_cursor) = page_rows(root)?;
    let mut forms = Vec::with_capacity(rows.len());
    for row in rows {
        let id: String = required(&row, "id")?;
        let name: String = required(&row, "name")?;
        let status = optional(&row, "status")?;
        if !valid_id(&id) || name.is_empty() {
            return None;
        }
        forms.push(LeadFormMetadata { id, name, status });
    }
    Some(LeadFormsPage { forms, next_cursor })
}

fn graph_retry_kind(bytes: &[u8]) -> Option<FailureKind> {
    let fields: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(bytes)).ok()?;
    let error = required(&fields, "error")?;
    let code: i64 = optional(&error, "code")?;
    let transient: bool = optional(&error, "is_transient")?;
    if matches!(code, 4 | 17 | 32 | 341 | 613 | 80000..=80014) {
        Some(FailureKind::RateLimit)
    } else {
        transient.then_some(FailureKind::Availability)
    }
}

fn required<T: DeserializeOwned>(fields: &ProviderFields, key: &str) -> Option<T> {
    serde_json::from_str(fields.0.get(key)?.get()).ok()
}
fn optional<T: DeserializeOwned + Default>(fields: &ProviderFields, key: &str) -> Option<T> {
    match fields.0.get(key).map(|raw| raw.get()) {
        None | Some("null") => Some(T::default()),
        Some(text) => serde_json::from_str(text).ok(),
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
