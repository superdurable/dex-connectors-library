// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use serde_json::value::RawValue;
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};

/// List CMS collections in a site.
pub struct ListCollectionsOperation(pub(crate) Arc<Client>);
impl Query for ListCollectionsOperation {
    type Input = ListCollectionsInput;
    type Output = ListCollectionsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListCollections::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = valid_id(&input.site_id)
            .then(|| format!("/sites/{}/collections", input.site_id))
            .ok_or("site ID must be 24 hexadecimal characters");
        read(
            &self.0,
            call,
            &ReadOperation {
                name: "listCollections",
                shape: "collections",
                has_not_found: true,
                branch: "listed",
                incomplete: "provider returned an incomplete collection list",
            },
            path,
            |body| ListCollectionsOutput { data: Some(body) },
        )
    }
}

/// Create the listCollections Step with its declared branch targets and retry policy.
pub fn new_list_collections_step<I>(
    config: QueryStepConfig<I, ListCollectionsOperation>,
) -> Result<QueryStep<I, ListCollectionsOperation>, ValidationError> {
    if config.connection.provider != "webflow" {
        return Err(ValidationError::new("Webflow connection provider differs"));
    }
    QueryStep::new(config)
}

/// Read a CMS collection and its schema.
pub struct GetCollectionOperation(pub(crate) Arc<Client>);
impl Query for GetCollectionOperation {
    type Input = GetCollectionInput;
    type Output = GetCollectionOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetCollection::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = valid_id(&input.collection_id)
            .then(|| format!("/collections/{}", input.collection_id))
            .ok_or("collection ID must be 24 hexadecimal characters");
        read(
            &self.0,
            call,
            &ReadOperation {
                name: "getCollection",
                shape: "id",
                has_not_found: true,
                branch: "found",
                incomplete: "provider returned an incomplete collection",
            },
            path,
            |body| GetCollectionOutput { data: Some(body) },
        )
    }
}

/// Create the getCollection Step with its declared branch targets and retry policy.
pub fn new_get_collection_step<I>(
    config: QueryStepConfig<I, GetCollectionOperation>,
) -> Result<QueryStep<I, GetCollectionOperation>, ValidationError> {
    if config.connection.provider != "webflow" {
        return Err(ValidationError::new("Webflow connection provider differs"));
    }
    QueryStep::new(config)
}

/// List a page of staged CMS items.
pub struct ListCollectionItemsOperation(pub(crate) Arc<Client>);
impl Query for ListCollectionItemsOperation {
    type Input = ListCollectionItemsInput;
    type Output = ListCollectionItemsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListCollectionItems::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = page_path(input, "").ok_or("invalid collection ID, limit, or offset");
        read(
            &self.0,
            call,
            &ReadOperation {
                name: "listCollectionItems",
                shape: "items",
                has_not_found: false,
                branch: "listed",
                incomplete: "provider returned an incomplete response",
            },
            path,
            |body| ListCollectionItemsOutput { data: Some(body) },
        )
    }
}

/// Create the listCollectionItems Step with its declared branch targets and retry policy.
pub fn new_list_collection_items_step<I>(
    config: QueryStepConfig<I, ListCollectionItemsOperation>,
) -> Result<QueryStep<I, ListCollectionItemsOperation>, ValidationError> {
    if config.connection.provider != "webflow" {
        return Err(ValidationError::new("Webflow connection provider differs"));
    }
    QueryStep::new(config)
}

/// Read a staged CMS item.
pub struct GetCollectionItemOperation(pub(crate) Arc<Client>);
impl Query for GetCollectionItemOperation {
    type Input = GetCollectionItemInput;
    type Output = GetCollectionItemOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetCollectionItem::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path =
            item_path(input, "").ok_or("collection and item IDs must be 24 hexadecimal characters");
        read(
            &self.0,
            call,
            &ReadOperation {
                name: "getCollectionItem",
                shape: "id",
                has_not_found: true,
                branch: "found",
                incomplete: "provider returned an incomplete response",
            },
            path,
            |body| GetCollectionItemOutput { data: Some(body) },
        )
    }
}

/// Create the getCollectionItem Step with its declared branch targets and retry policy.
pub fn new_get_collection_item_step<I>(
    config: QueryStepConfig<I, GetCollectionItemOperation>,
) -> Result<QueryStep<I, GetCollectionItemOperation>, ValidationError> {
    if config.connection.provider != "webflow" {
        return Err(ValidationError::new("Webflow connection provider differs"));
    }
    QueryStep::new(config)
}

/// List a page of published CMS items.
pub struct ListLiveCollectionItemsOperation(pub(crate) Arc<Client>);
impl Query for ListLiveCollectionItemsOperation {
    type Input = ListCollectionItemsInput;
    type Output = ListCollectionItemsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListLiveCollectionItems::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = page_path(input, "/live").ok_or("invalid collection ID, limit, or offset");
        read(
            &self.0,
            call,
            &ReadOperation {
                name: "listLiveCollectionItems",
                shape: "items",
                has_not_found: false,
                branch: "listed",
                incomplete: "provider returned an incomplete item list",
            },
            path,
            |body| ListCollectionItemsOutput { data: Some(body) },
        )
    }
}

/// Create the listLiveCollectionItems Step with its declared branch targets and retry policy.
pub fn new_list_live_collection_items_step<I>(
    config: QueryStepConfig<I, ListLiveCollectionItemsOperation>,
) -> Result<QueryStep<I, ListLiveCollectionItemsOperation>, ValidationError> {
    if config.connection.provider != "webflow" {
        return Err(ValidationError::new("Webflow connection provider differs"));
    }
    QueryStep::new(config)
}

/// Read a published CMS item.
pub struct GetLiveCollectionItemOperation(pub(crate) Arc<Client>);
impl Query for GetLiveCollectionItemOperation {
    type Input = GetCollectionItemInput;
    type Output = GetCollectionItemOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetLiveCollectionItem::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = item_path(input, "/live")
            .ok_or("collection and item IDs must be 24 hexadecimal characters");
        read(
            &self.0,
            call,
            &ReadOperation {
                name: "getLiveCollectionItem",
                shape: "id",
                has_not_found: true,
                branch: "found",
                incomplete: "provider returned an incomplete item",
            },
            path,
            |body| GetCollectionItemOutput { data: Some(body) },
        )
    }
}

/// Create the getLiveCollectionItem Step with its declared branch targets and retry policy.
pub fn new_get_live_collection_item_step<I>(
    config: QueryStepConfig<I, GetLiveCollectionItemOperation>,
) -> Result<QueryStep<I, GetLiveCollectionItemOperation>, ValidationError> {
    if config.connection.provider != "webflow" {
        return Err(ValidationError::new("Webflow connection provider differs"));
    }
    QueryStep::new(config)
}

struct ReadOperation {
    name: &'static str,
    shape: &'static str,
    has_not_found: bool,
    branch: &'static str,
    incomplete: &'static str,
}

fn read<O: Default>(
    client: &Client,
    call: &Call<'_>,
    operation: &ReadOperation,
    path: Result<String, &str>,
    output: impl FnOnce(Box<RawValue>) -> O,
) -> QueryAttempt<O> {
    let failure = |kind, message: &str| Failure::new(kind, "webflow", operation.name, message);
    let failed = |branch: &str, kind, message: &str| {
        QueryAttempt::branch(
            branch,
            O::default(),
            Receipt::default(),
            Some(failure(kind, message)),
        )
    };
    let retry = |kind, message: &str, delay| QueryAttempt::retry(failure(kind, message), delay);
    let path = match path {
        Ok(path) => path,
        Err(message) => return failed("defect", FailureKind::Validation, message),
    };
    let token = match client.resolve_token(call) {
        Ok(token) => token,
        Err(message) => return failed("defect", FailureKind::Authentication, message),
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
            let kind = if status == 429 {
                FailureKind::RateLimit
            } else {
                FailureKind::Availability
            };
            return retry(kind, "provider is temporarily unavailable", delay);
        }
        404 if operation.has_not_found => {
            return failed("notFound", FailureKind::NotFound, "resource was not found");
        }
        200 => {}
        _ => {
            let kind = match status {
                400 | 422 => FailureKind::Validation,
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            return failed(
                "providerRejected",
                kind,
                &format!("provider rejected the request with HTTP {status}"),
            );
        }
    }
    let body = match providerhttp::read_bounded_body(&mut response, client.max_response_bytes) {
        Ok(body) => body,
        Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
            return failed(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "provider response exceeded the configured limit",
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
    let text = String::from_utf8_lossy(&body);
    let Ok(document) = serde_json::from_str::<Box<RawValue>>(&text) else {
        return failed(
            "invalidResponse",
            FailureKind::Protocol,
            "provider returned malformed JSON",
        );
    };
    let fields: BTreeMap<String, &RawValue> =
        serde_json::from_str(document.get()).unwrap_or_default();
    let valid = fields
        .get(operation.shape)
        .is_some_and(|field| match operation.shape {
            "id" => serde_json::from_str::<String>(field.get()).is_ok_and(|id| !id.is_empty()),
            "items" => field.get().starts_with('['),
            _ => field.get() != "null",
        });
    if !valid {
        return failed(
            "invalidResponse",
            FailureKind::Protocol,
            operation.incomplete,
        );
    }
    QueryAttempt::branch(operation.branch, output(document), Receipt::default(), None)
}

fn valid_id(id: &str) -> bool {
    id.len() == 24 && id.bytes().all(|b| b.is_ascii_hexdigit())
}
fn item_path(input: &GetCollectionItemInput, suffix: &str) -> Option<String> {
    (valid_id(&input.collection_id) && valid_id(&input.item_id)).then(|| {
        format!(
            "/collections/{}/items/{}{suffix}",
            input.collection_id, input.item_id
        )
    })
}
fn page_path(input: &ListCollectionItemsInput, suffix: &str) -> Option<String> {
    if !valid_id(&input.collection_id) || !(0..=100).contains(&input.limit) || input.offset < 0 {
        return None;
    }
    let mut path = format!("/collections/{}/items{suffix}", input.collection_id);
    if input.limit > 0 {
        path.push_str(&format!("?limit={}", input.limit))
    }
    if input.offset > 0 {
        path.push(if input.limit > 0 { '&' } else { '?' });
        path.push_str(&format!("offset={}", input.offset))
    }
    Some(path)
}
