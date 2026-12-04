// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use serde::de::DeserializeOwned;
use std::{sync::Arc, time::SystemTime};

const MEDIA_FIELDS: &str = "id%2Ccaption%2Cmedia_type%2Ctimestamp%2Cpermalink";

/// Read the public identity and media count of a professional account.
pub struct GetAccountOperation(pub(crate) Arc<Client>);
impl Query for GetAccountOperation {
    type Input = GetAccountInput;
    type Output = InstagramAccount;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetAccount::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read_graph(
            call,
            "getAccount",
            "found",
            valid_id(&input.ig_user_id)
                .then(|| format!("/{}?fields=id%2Cusername%2Cmedia_count", input.ig_user_id)),
            account,
        )
    }
}

/// Bind the getAccount operation to a named Instagram connection and its branch targets.
pub fn new_get_account_step<I>(
    config: QueryStepConfig<I, GetAccountOperation>,
) -> Result<QueryStep<I, GetAccountOperation>, ValidationError> {
    if config.connection.provider != "instagram-business" {
        return Err(ValidationError::new("Instagram Business provider differs"));
    }
    QueryStep::new(config)
}
/// Read public metadata for one media object.
pub struct GetMediaOperation(pub(crate) Arc<Client>);
impl Query for GetMediaOperation {
    type Input = GetMediaInput;
    type Output = InstagramMedia;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetMedia::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read_graph(
            call,
            "getMedia",
            "found",
            valid_id(&input.media_id).then(|| format!("/{}?fields={MEDIA_FIELDS}", input.media_id)),
            media,
        )
    }
}

/// Bind the getMedia operation to a named Instagram connection and its branch targets.
pub fn new_get_media_step<I>(
    config: QueryStepConfig<I, GetMediaOperation>,
) -> Result<QueryStep<I, GetMediaOperation>, ValidationError> {
    if config.connection.provider != "instagram-business" {
        return Err(ValidationError::new("Instagram Business provider differs"));
    }
    QueryStep::new(config)
}
/// List one page of media for a professional account.
pub struct ListMediaOperation(pub(crate) Arc<Client>);
impl Query for ListMediaOperation {
    type Input = ListMediaInput;
    type Output = MediaListPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListMedia::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0
            .read_graph(call, "listMedia", "listed", page_path(input), page)
    }
}

/// Bind the listMedia operation to a named Instagram connection and its branch targets.
pub fn new_list_media_step<I>(
    config: QueryStepConfig<I, ListMediaOperation>,
) -> Result<QueryStep<I, ListMediaOperation>, ValidationError> {
    if config.connection.provider != "instagram-business" {
        return Err(ValidationError::new("Instagram Business provider differs"));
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
        project: fn(&ProviderFields) -> Option<O>,
    ) -> QueryAttempt<O> {
        let failure = |kind, message| Failure::new(kind, "instagram-business", operation, message);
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
                "Invalid Instagram resource or cursor",
            );
        };
        let token = match self.credentials.resolve(call) {
            Ok(token) if providerhttp::is_header_safe_credential(token.reveal()) => token,
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Instagram credential unavailable or unsafe",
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
        if body.as_ref().is_ok_and(|bytes| {
            bytes
                .windows(token.reveal().len())
                .any(|window| window == token.reveal().as_bytes())
        }) {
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
                "Instagram resource was not found",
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

fn page_path(input: &ListMediaInput) -> Option<String> {
    if !valid_id(&input.ig_user_id)
        || input.after.len() > 4096
        || input.after.contains(['\r', '\n', '\0'])
    {
        return None;
    }
    let mut query = form_urlencoded::Serializer::new(String::new());
    if !input.after.is_empty() {
        query.append_pair("after", &input.after);
    }
    query
        .append_pair("fields", "id,caption,media_type,timestamp,permalink")
        .append_pair("limit", "100");
    Some(format!(
        "/{}/media?{}",
        input.ig_user_id,
        query.finish().replace('*', "%2A").replace("%7E", "~")
    ))
}

fn account(fields: &ProviderFields) -> Option<InstagramAccount> {
    let id: String = required(fields, "id")?;
    let username: String = required(fields, "username")?;
    let media_count: i64 = required(fields, "media_count")?;
    (valid_id(&id) && !username.is_empty() && media_count >= 0).then_some(InstagramAccount {
        id,
        username,
        media_count,
    })
}

fn media(fields: &ProviderFields) -> Option<InstagramMedia> {
    let id: String = required(fields, "id")?;
    let media_type: String = required(fields, "media_type")?;
    let timestamp: String = required(fields, "timestamp")?;
    let caption: String = optional(fields, "caption")?;
    let permalink: String = optional(fields, "permalink")?;
    (valid_id(&id)
        && !media_type.is_empty()
        && !timestamp.is_empty()
        && (permalink.is_empty() || permalink.starts_with("https://")))
    .then_some(InstagramMedia {
        id,
        caption,
        timestamp,
        permalink,
        media_type,
    })
}

fn page(fields: &ProviderFields) -> Option<MediaListPage> {
    let data: Vec<ProviderFields> = required(fields, "data")?;
    let paging = optional(fields, "paging")?;
    let cursors = optional(&paging, "cursors")?;
    let next_cursor: String = optional(&cursors, "after")?;
    if data.len() > 100 || next_cursor.len() > 4096 {
        return None;
    }
    Some(MediaListPage {
        media: data.iter().map(media).collect::<Option<Vec<_>>>()?,
        next_cursor,
    })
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
