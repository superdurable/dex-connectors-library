// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::generated_definitions::{GetObject, ListObjects, SearchObjects};
use crate::records::{envelope, page, record, timestamp, valid_cursor, valid_id};
use crate::transport::{Exchange, Rejection};
use crate::{CRMObject, Client, ObjectPage};
use chrono::SecondsFormat;
use dex_connectors_sdk::{Call, FailureKind, Query, QueryAttempt, QueryDefinition, Receipt};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

/// Identifies one CRM record to retrieve.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetObjectInput {
    /// Collection name: persons, organizations, or deals.
    pub object_type: String,
    /// Pipedrive record ID as a positive decimal string.
    pub object_id: String,
}

/// Selects one page of partial search results.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchObjectsInput {
    /// Collection name: persons, organizations, or deals.
    pub object_type: String,
    /// Search text with at least two characters, or one for exact match.
    pub term: String,
    /// Fields to search. Empty searches all supported fields.
    pub fields: Vec<String>,
    /// Whether to match the whole field, case-insensitively.
    pub exact_match: bool,
    /// Limits persons or deals to this organization ID.
    pub organization_id: String,
    /// Limits deals to this person ID.
    pub person_id: String,
    /// Limits deals to open, won, or lost statuses.
    pub statuses: Vec<String>,
    /// Page size from 1 to 500. Zero uses 25.
    pub limit: i64,
    /// Cursor from the previous page.
    pub cursor: String,
}

/// Selects one page of full records, optionally filtered and sorted.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListObjectsInput {
    /// Collection name: persons, organizations, or deals.
    pub object_type: String,
    /// Inclusive lower bound for update time in RFC 3339 format.
    pub updated_since: String,
    /// Exclusive upper bound for update time in RFC 3339 format.
    pub updated_until: String,
    /// Limits results to this owner ID.
    pub owner_id: String,
    /// Limits persons or deals to this organization ID.
    pub organization_id: String,
    /// Limits deals to this person ID.
    pub person_id: String,
    /// Limits deals to this pipeline ID.
    pub pipeline_id: String,
    /// Limits deals to this stage ID.
    pub stage_id: String,
    /// Limits deals to open, won, lost, or deleted statuses.
    pub statuses: Vec<String>,
    /// Up to 15 custom field keys. Empty retrieves them all.
    pub custom_field_keys: Vec<String>,
    /// Orders results by id, update_time, or add_time.
    pub sort_by: String,
    /// Sort direction asc or desc. Empty uses ascending order.
    pub sort_direction: String,
    /// Page size from 1 to 500. Zero uses 25.
    pub limit: i64,
    /// Cursor from the previous page.
    pub cursor: String,
}

/// Reads one full CRM record by ID.
pub struct GetObjectOperation(Arc<Client>);
/// Searches one page of partial CRM records.
pub struct SearchObjectsOperation(Arc<Client>);
/// Lists one page of full CRM records.
pub struct ListObjectsOperation(Arc<Client>);

impl Client {
    /// Bind the full record lookup.
    pub fn get_object(self: &Arc<Self>) -> GetObjectOperation {
        GetObjectOperation(self.clone())
    }

    /// Bind the paginated search.
    pub fn search_objects(self: &Arc<Self>) -> SearchObjectsOperation {
        SearchObjectsOperation(self.clone())
    }

    /// Bind the paginated list.
    pub fn list_objects(self: &Arc<Self>) -> ListObjectsOperation {
        ListObjectsOperation(self.clone())
    }
}

impl Query for GetObjectOperation {
    type Input = GetObjectInput;
    type Output = CRMObject;

    fn definition(&self) -> QueryDefinition {
        GetObject::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = if valid_object_type(&input.object_type) && valid_id(&input.object_id) {
            Ok(format!("/api/v2/{}/{}", input.object_type, input.object_id))
        } else {
            Err("objectType and a positive decimal objectId are required")
        };
        read(
            &self.0,
            call,
            "getObject",
            path,
            "found",
            &input.object_id,
            |exchange| {
                let (data, _) = envelope(&exchange.body)?;
                let object = record(data, &input.object_type, false)?;
                (object.id == input.object_id).then_some(object)
            },
        )
    }
}

impl Query for SearchObjectsOperation {
    type Input = SearchObjectsInput;
    type Output = ObjectPage;

    fn definition(&self) -> QueryDefinition {
        SearchObjects::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "searchObjects",
            search_path(input),
            "searched",
            "",
            |exchange| page(&exchange.body, &input.object_type, true),
        )
    }
}

impl Query for ListObjectsOperation {
    type Input = ListObjectsInput;
    type Output = ObjectPage;

    fn definition(&self) -> QueryDefinition {
        ListObjects::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listObjects",
            list_path(input),
            "listed",
            "",
            |exchange| page(&exchange.body, &input.object_type, false),
        )
    }
}

fn read<T: Default>(
    client: &Client,
    call: &Call<'_>,
    operation: &str,
    path: Result<String, &'static str>,
    success_branch: &str,
    object_id: &str,
    decode: impl FnOnce(&Exchange) -> Option<T>,
) -> QueryAttempt<T> {
    let path = match path {
        Ok(path) => path,
        Err(message) => {
            return Rejection::branch("defect", FailureKind::Validation, message)
                .attempt(operation, Receipt::default());
        }
    };
    let exchange = match client.get(call, &path) {
        Ok(exchange) => exchange,
        Err(error) => return error.attempt(operation, Receipt::default()),
    };
    let receipt = exchange.receipt(object_id);
    if let Some(error) = exchange.rejection(!object_id.is_empty()) {
        return error.attempt(operation, receipt);
    }
    match decode(&exchange) {
        Some(result) => QueryAttempt::branch(success_branch, result, receipt, None),
        None => Rejection::branch(
            "invalidResponse",
            FailureKind::Protocol,
            "Pipedrive returned a malformed response",
        )
        .attempt(operation, receipt),
    }
}

type Parameters<'a> = url::form_urlencoded::Serializer<'a, String>;

fn search_path(input: &SearchObjectsInput) -> Result<String, &'static str> {
    let allowed_fields: &[&str] = match input.object_type.as_str() {
        "persons" => &["name", "email", "phone", "notes", "custom_fields"],
        "organizations" => &["name", "address", "notes", "custom_fields"],
        "deals" => &["title", "notes", "custom_fields"],
        _ => return Err("objectType must be persons, organizations, or deals"),
    };
    let min_term = if input.exact_match { 1 } else { 2 };
    if input.term.trim().chars().count() < min_term || input.term.chars().count() > 255 {
        return Err("search term length is outside the supported range");
    }
    let mut query = Parameters::new(String::new());
    query.append_pair("term", &input.term);
    append_choices(&mut query, "fields", &input.fields, allowed_fields)?;
    if input.exact_match {
        query.append_pair("exact_match", "true");
    }
    let filters = [
        (
            "organization_id",
            input.organization_id.as_str(),
            input.object_type != "organizations",
        ),
        (
            "person_id",
            input.person_id.as_str(),
            input.object_type == "deals",
        ),
    ];
    append_ids(&mut query, &filters)?;
    append_statuses(&mut query, &input.object_type, &input.statuses, false)?;
    append_paging(&mut query, input.limit, &input.cursor)?;
    Ok(format!(
        "/api/v2/{}/search?{}",
        input.object_type,
        query.finish()
    ))
}

fn list_path(input: &ListObjectsInput) -> Result<String, &'static str> {
    if !valid_object_type(&input.object_type) {
        return Err("objectType must be persons, organizations, or deals");
    }
    let mut query = Parameters::new(String::new());
    let since = append_time(&mut query, "updated_since", &input.updated_since)?;
    let until = append_time(&mut query, "updated_until", &input.updated_until)?;
    if since
        .zip(until)
        .is_some_and(|(since, until)| until <= since)
    {
        return Err("updatedUntil must be after updatedSince");
    }
    let is_deal = input.object_type == "deals";
    let filters = [
        ("owner_id", input.owner_id.as_str(), true),
        (
            "org_id",
            input.organization_id.as_str(),
            input.object_type != "organizations",
        ),
        ("person_id", input.person_id.as_str(), is_deal),
        ("pipeline_id", input.pipeline_id.as_str(), is_deal),
        ("stage_id", input.stage_id.as_str(), is_deal),
    ];
    append_ids(&mut query, &filters)?;
    append_statuses(&mut query, &input.object_type, &input.statuses, true)?;

    let sort_by = if input.sort_by.is_empty() && since.is_some() {
        "update_time"
    } else {
        &input.sort_by
    };
    let sort_fields = [
        (
            "sort_by",
            sort_by,
            ["id", "update_time", "add_time"].as_slice(),
        ),
        (
            "sort_direction",
            input.sort_direction.as_str(),
            ["asc", "desc"].as_slice(),
        ),
    ];
    for (key, value, allowed) in sort_fields {
        if !value.is_empty() {
            if !allowed.contains(&value) {
                return Err("sort value is unsupported");
            }
            query.append_pair(key, value);
        }
    }
    if input.custom_field_keys.len() > 15
        || input
            .custom_field_keys
            .iter()
            .any(|key| !valid_custom_field_key(key))
    {
        return Err(
            "customFieldKeys must contain at most 15 lowercase hexadecimal keys of length 40",
        );
    }
    if !input.custom_field_keys.is_empty() {
        query.append_pair("custom_fields", &input.custom_field_keys.join(","));
    }
    append_paging(&mut query, input.limit, &input.cursor)?;
    Ok(format!("/api/v2/{}?{}", input.object_type, query.finish()))
}

fn append_ids(
    query: &mut Parameters<'_>,
    filters: &[(&str, &str, bool)],
) -> Result<(), &'static str> {
    for &(parameter, id, supported) in filters {
        if !id.is_empty() {
            if !supported || !valid_id(id) {
                return Err("ID filter is invalid for this object type");
            }
            query.append_pair(parameter, id);
        }
    }
    Ok(())
}

fn append_statuses(
    query: &mut Parameters<'_>,
    object_type: &str,
    statuses: &[String],
    allows_deleted: bool,
) -> Result<(), &'static str> {
    if !statuses.is_empty() && object_type != "deals" {
        return Err("statuses filter only deals");
    }
    let choices = ["open", "won", "lost", "deleted"];
    append_choices(
        query,
        "status",
        statuses,
        &choices[..if allows_deleted { 4 } else { 3 }],
    )
}

fn append_choices(
    query: &mut Parameters<'_>,
    name: &str,
    values: &[String],
    allowed: &[&str],
) -> Result<(), &'static str> {
    let mut distinct = Vec::new();
    for value in values {
        if !allowed.contains(&value.as_str()) {
            return Err("field or status is not supported for this object type");
        }
        if !distinct.contains(&value.as_str()) {
            distinct.push(value.as_str());
        }
    }
    if !distinct.is_empty() {
        query.append_pair(name, &distinct.join(","));
    }
    Ok(())
}

fn append_time(
    query: &mut Parameters<'_>,
    name: &str,
    value: &str,
) -> Result<Option<chrono::DateTime<chrono::Utc>>, &'static str> {
    if value.is_empty() {
        return Ok(None);
    }
    let value = timestamp(value).ok_or("update time must be an RFC 3339 timestamp")?;
    if value.to_rfc3339_opts(SecondsFormat::Nanos, true) == "0001-01-01T00:00:00.000000000Z" {
        return Ok(None);
    }
    query.append_pair(name, &value.to_rfc3339_opts(SecondsFormat::Secs, true));
    Ok(Some(value))
}

fn append_paging(query: &mut Parameters<'_>, limit: i64, cursor: &str) -> Result<(), &'static str> {
    let limit = if limit == 0 { 25 } else { limit };
    if !(1..=500).contains(&limit) || !valid_cursor(cursor) {
        return Err("limit or cursor is invalid");
    }
    query.append_pair("limit", &limit.to_string());
    if !cursor.is_empty() {
        query.append_pair("cursor", cursor);
    }
    Ok(())
}

pub(crate) fn valid_object_type(object_type: &str) -> bool {
    matches!(object_type, "persons" | "organizations" | "deals")
}

pub(crate) fn valid_custom_field_key(key: &str) -> bool {
    key.len() == 40
        && key
            .bytes()
            .all(|c| c.is_ascii_digit() || (b'a'..=b'f').contains(&c))
}

/// Bind the Pipedrive lookup to a Dex Step with the configured branch targets.
pub fn new_get_object_step<Input>(
    config: dex_connectors_sdk::QueryStepConfig<Input, GetObjectOperation>,
) -> Result<
    dex_connectors_sdk::QueryStep<Input, GetObjectOperation>,
    dex_connectors_sdk::ValidationError,
> {
    if config.connection.provider != "pipedrive" {
        return Err(dex_connectors_sdk::ValidationError::new(
            "Pipedrive connection provider is invalid",
        ));
    }
    dex_connectors_sdk::QueryStep::new(config)
}

/// Bind the Pipedrive search to a Dex Step with the configured branch targets.
pub fn new_search_objects_step<Input>(
    config: dex_connectors_sdk::QueryStepConfig<Input, SearchObjectsOperation>,
) -> Result<
    dex_connectors_sdk::QueryStep<Input, SearchObjectsOperation>,
    dex_connectors_sdk::ValidationError,
> {
    if config.connection.provider != "pipedrive" {
        return Err(dex_connectors_sdk::ValidationError::new(
            "Pipedrive connection provider is invalid",
        ));
    }
    dex_connectors_sdk::QueryStep::new(config)
}

/// Bind the Pipedrive list to a Dex Step with the configured branch targets.
pub fn new_list_objects_step<Input>(
    config: dex_connectors_sdk::QueryStepConfig<Input, ListObjectsOperation>,
) -> Result<
    dex_connectors_sdk::QueryStep<Input, ListObjectsOperation>,
    dex_connectors_sdk::ValidationError,
> {
    if config.connection.provider != "pipedrive" {
        return Err(dex_connectors_sdk::ValidationError::new(
            "Pipedrive connection provider is invalid",
        ));
    }
    dex_connectors_sdk::QueryStep::new(config)
}
