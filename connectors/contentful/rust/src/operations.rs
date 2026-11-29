// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use serde_json::value::RawValue;
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};

/// Read a published entry.
pub struct GetEntryOperation(pub(crate) Arc<Client>);
impl Query for GetEntryOperation {
    type Input = GetEntryInput;
    type Output = GetEntryOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetEntry::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getEntry",
            "found",
            get_entry_path(input),
            |raw| document(raw, false).map(|data| GetEntryOutput { data: Some(data) }),
        )
    }
}
/// Bind a getEntry Step using its manifest retry policy and branch targets.
pub fn new_get_entry_step<I>(
    config: QueryStepConfig<I, GetEntryOperation>,
) -> Result<QueryStep<I, GetEntryOperation>, ValidationError> {
    if config.connection.provider != "contentful" {
        return Err(ValidationError::new(
            "Contentful connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// List one page of published entries.
pub struct ListEntriesOperation(pub(crate) Arc<Client>);
impl Query for ListEntriesOperation {
    type Input = ListEntriesInput;
    type Output = ListEntriesOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListEntries::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listEntries",
            "listed",
            list_entries_path(input),
            |raw| document(raw, true).map(|data| ListEntriesOutput { data: Some(data) }),
        )
    }
}
/// Bind a listEntries Step using its manifest retry policy and branch targets.
pub fn new_list_entries_step<I>(
    config: QueryStepConfig<I, ListEntriesOperation>,
) -> Result<QueryStep<I, ListEntriesOperation>, ValidationError> {
    if config.connection.provider != "contentful" {
        return Err(ValidationError::new(
            "Contentful connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// Read a published asset.
pub struct GetAssetOperation(pub(crate) Arc<Client>);
impl Query for GetAssetOperation {
    type Input = GetAssetInput;
    type Output = ContentfulReadOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetAsset::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getAsset",
            "found",
            get_asset_path(input),
            |raw| document(raw, false).map(|data| ContentfulReadOutput { data: Some(data) }),
        )
    }
}
/// Bind a getAsset Step using its manifest retry policy and branch targets.
pub fn new_get_asset_step<I>(
    config: QueryStepConfig<I, GetAssetOperation>,
) -> Result<QueryStep<I, GetAssetOperation>, ValidationError> {
    if config.connection.provider != "contentful" {
        return Err(ValidationError::new(
            "Contentful connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// List one page of published assets.
pub struct ListAssetsOperation(pub(crate) Arc<Client>);
impl Query for ListAssetsOperation {
    type Input = ContentfulPageInput;
    type Output = ContentfulReadOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListAssets::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listAssets",
            "listed",
            list_assets_path(input),
            |raw| document(raw, true).map(|data| ContentfulReadOutput { data: Some(data) }),
        )
    }
}
/// Bind a listAssets Step using its manifest retry policy and branch targets.
pub fn new_list_assets_step<I>(
    config: QueryStepConfig<I, ListAssetsOperation>,
) -> Result<QueryStep<I, ListAssetsOperation>, ValidationError> {
    if config.connection.provider != "contentful" {
        return Err(ValidationError::new(
            "Contentful connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// Read a published content type.
pub struct GetContentTypeOperation(pub(crate) Arc<Client>);
impl Query for GetContentTypeOperation {
    type Input = GetContentTypeInput;
    type Output = ContentfulReadOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetContentType::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getContentType",
            "found",
            get_content_type_path(input),
            |raw| document(raw, false).map(|data| ContentfulReadOutput { data: Some(data) }),
        )
    }
}
/// Bind a getContentType Step using its manifest retry policy and branch targets.
pub fn new_get_content_type_step<I>(
    config: QueryStepConfig<I, GetContentTypeOperation>,
) -> Result<QueryStep<I, GetContentTypeOperation>, ValidationError> {
    if config.connection.provider != "contentful" {
        return Err(ValidationError::new(
            "Contentful connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// List one page of content types.
pub struct ListContentTypesOperation(pub(crate) Arc<Client>);
impl Query for ListContentTypesOperation {
    type Input = ContentfulPageInput;
    type Output = ContentfulReadOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListContentTypes::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listContentTypes",
            "listed",
            list_content_types_path(input),
            |raw| document(raw, true).map(|data| ContentfulReadOutput { data: Some(data) }),
        )
    }
}
/// Bind a listContentTypes Step using its manifest retry policy and branch targets.
pub fn new_list_content_types_step<I>(
    config: QueryStepConfig<I, ListContentTypesOperation>,
) -> Result<QueryStep<I, ListContentTypesOperation>, ValidationError> {
    if config.connection.provider != "contentful" {
        return Err(ValidationError::new(
            "Contentful connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// Read the space metadata.
pub struct GetSpaceOperation(pub(crate) Arc<Client>);
impl Query for GetSpaceOperation {
    type Input = GetSpaceInput;
    type Output = ContentfulReadOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetSpace::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getSpace",
            "found",
            get_space_path(input),
            |raw| document(raw, false).map(|data| ContentfulReadOutput { data: Some(data) }),
        )
    }
}
/// Bind a getSpace Step using its manifest retry policy and branch targets.
pub fn new_get_space_step<I>(
    config: QueryStepConfig<I, GetSpaceOperation>,
) -> Result<QueryStep<I, GetSpaceOperation>, ValidationError> {
    if config.connection.provider != "contentful" {
        return Err(ValidationError::new(
            "Contentful connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// List one page of environment locales.
pub struct ListLocalesOperation(pub(crate) Arc<Client>);
impl Query for ListLocalesOperation {
    type Input = ContentfulPageInput;
    type Output = ContentfulReadOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListLocales::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "listLocales",
            "listed",
            list_locales_path(input),
            |raw| document(raw, true).map(|data| ContentfulReadOutput { data: Some(data) }),
        )
    }
}
/// Bind a listLocales Step using its manifest retry policy and branch targets.
pub fn new_list_locales_step<I>(
    config: QueryStepConfig<I, ListLocalesOperation>,
) -> Result<QueryStep<I, ListLocalesOperation>, ValidationError> {
    if config.connection.provider != "contentful" {
        return Err(ValidationError::new(
            "Contentful connection provider differs",
        ));
    }
    QueryStep::new(config)
}
fn valid_id(id: &str) -> bool {
    !id.is_empty()
        && id
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
}
fn pagination(limit: i64, skip: i64) -> Result<String, &'static str> {
    if !(0..=1000).contains(&limit) || skip < 0 {
        return Err("invalid pagination");
    }
    let mut query = Vec::new();
    if limit > 0 {
        query.push(format!("limit={limit}"));
    }
    if skip > 0 {
        query.push(format!("skip={skip}"));
    }
    Ok(if query.is_empty() {
        String::new()
    } else {
        format!("?{}", query.join("&"))
    })
}
fn document(raw: &RawValue, collection: bool) -> Option<Box<RawValue>> {
    let root: BTreeMap<String, &RawValue> = serde_json::from_str(raw.get()).ok()?;
    if collection {
        serde_json::from_str::<Vec<&RawValue>>(root.get("items")?.get()).ok()?;
    } else {
        serde_json::from_str::<BTreeMap<String, &RawValue>>(root.get("sys")?.get()).ok()?;
    }
    Some(raw.to_owned())
}
fn get_entry_path(input: &GetEntryInput) -> Result<String, &'static str> {
    if !valid_id(&input.space_id) || !valid_id(&input.environment_id) || !valid_id(&input.entry_id)
    {
        return Err("invalid resource identifier");
    }
    Ok(format!(
        "/spaces/{}/environments/{}/entries/{}",
        input.space_id, input.environment_id, input.entry_id
    ))
}
fn list_entries_path(input: &ListEntriesInput) -> Result<String, &'static str> {
    if !valid_id(&input.space_id) || !valid_id(&input.environment_id) {
        return Err("invalid resource identifier");
    }
    Ok(format!(
        "/spaces/{}/environments/{}/entries{}",
        input.space_id,
        input.environment_id,
        pagination(input.limit, input.skip)?
    ))
}
fn get_asset_path(input: &GetAssetInput) -> Result<String, &'static str> {
    if !valid_id(&input.space_id) || !valid_id(&input.environment_id) || !valid_id(&input.asset_id)
    {
        return Err("invalid resource identifier");
    }
    Ok(format!(
        "/spaces/{}/environments/{}/assets/{}",
        input.space_id, input.environment_id, input.asset_id
    ))
}
fn list_assets_path(input: &ContentfulPageInput) -> Result<String, &'static str> {
    if !valid_id(&input.space_id) || !valid_id(&input.environment_id) {
        return Err("invalid resource identifier");
    }
    Ok(format!(
        "/spaces/{}/environments/{}/assets{}",
        input.space_id,
        input.environment_id,
        pagination(input.limit, input.skip)?
    ))
}
fn get_content_type_path(input: &GetContentTypeInput) -> Result<String, &'static str> {
    if !valid_id(&input.space_id)
        || !valid_id(&input.environment_id)
        || !valid_id(&input.content_type_id)
    {
        return Err("invalid resource identifier");
    }
    Ok(format!(
        "/spaces/{}/environments/{}/content_types/{}",
        input.space_id, input.environment_id, input.content_type_id
    ))
}
fn list_content_types_path(input: &ContentfulPageInput) -> Result<String, &'static str> {
    if !valid_id(&input.space_id) || !valid_id(&input.environment_id) {
        return Err("invalid resource identifier");
    }
    Ok(format!(
        "/spaces/{}/environments/{}/content_types{}",
        input.space_id,
        input.environment_id,
        pagination(input.limit, input.skip)?
    ))
}
fn get_space_path(input: &GetSpaceInput) -> Result<String, &'static str> {
    if !valid_id(&input.space_id) {
        return Err("invalid resource identifier");
    }
    Ok(format!("/spaces/{}", input.space_id))
}
fn list_locales_path(input: &ContentfulPageInput) -> Result<String, &'static str> {
    if !valid_id(&input.space_id) || !valid_id(&input.environment_id) {
        return Err("invalid resource identifier");
    }
    Ok(format!(
        "/spaces/{}/environments/{}/locales{}",
        input.space_id,
        input.environment_id,
        pagination(input.limit, input.skip)?
    ))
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
            Some(Failure::new(kind, "contentful", operation, message)),
        )
    };
    let retry = |kind, message, delay| {
        QueryAttempt::retry(Failure::new(kind, "contentful", operation, message), delay)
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
        404 if branch == "found" => {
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
                "provider rejected the delivery token",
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
