// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use serde::de::DeserializeOwned;
use std::{sync::Arc, time::SystemTime};

/// Read a public X profile by username.
pub struct GetUserOperation(pub(crate) Arc<Client>);
impl Query for GetUserOperation {
    type Input = GetUserInput;
    type Output = UserMetadata;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetUser::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getUser",
            valid_username(&input.username)
                .then(|| format!("/users/by/username/{}", input.username)),
            |fields| user(fields, &input.username),
        )
    }
}

/// Bind the getUser operation to a named X connection and its branch targets.
pub fn new_get_user_step<I>(
    config: QueryStepConfig<I, GetUserOperation>,
) -> Result<QueryStep<I, GetUserOperation>, ValidationError> {
    if config.connection.provider != "x-twitter" {
        return Err(ValidationError::new("X provider differs"));
    }
    QueryStep::new(config)
}
/// Read a public X Post by ID.
pub struct GetPostOperation(pub(crate) Arc<Client>);
impl Query for GetPostOperation {
    type Input = GetPostInput;
    type Output = PostMetadata;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetPost::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getPost",
            valid_id(&input.post_id).then(|| format!("/tweets/{}", input.post_id)),
            |fields| {
                let post = post(&field::<ProviderFields>(fields, "data")??)?;
                (post.id == input.post_id).then_some(post)
            },
        )
    }
}

/// Bind the getPost operation to a named X connection and its branch targets.
pub fn new_get_post_step<I>(
    config: QueryStepConfig<I, GetPostOperation>,
) -> Result<QueryStep<I, GetPostOperation>, ValidationError> {
    if config.connection.provider != "x-twitter" {
        return Err(ValidationError::new("X provider differs"));
    }
    QueryStep::new(config)
}
/// Search one page of recent public Posts.
pub struct SearchRecentPostsOperation(pub(crate) Arc<Client>);
impl Query for SearchRecentPostsOperation {
    type Input = SearchRecentPostsInput;
    type Output = PostPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchRecentPosts::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0
            .read(call, "searchRecentPosts", search_path(input), page)
    }
}

/// Bind the searchRecentPosts operation to a named X connection and its branch targets.
pub fn new_search_recent_posts_step<I>(
    config: QueryStepConfig<I, SearchRecentPostsOperation>,
) -> Result<QueryStep<I, SearchRecentPostsOperation>, ValidationError> {
    if config.connection.provider != "x-twitter" {
        return Err(ValidationError::new("X provider differs"));
    }
    QueryStep::new(config)
}

impl Client {
    fn read<O: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: Option<String>,
        project: impl FnOnce(&ProviderFields) -> Option<O>,
    ) -> QueryAttempt<O> {
        let failure = |kind, message| Failure::new(kind, "x-twitter", operation, message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                O::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "X request must be retried"), delay);
        let Some(path) = path else {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid X resource or cursor",
            );
        };
        let token = match self.credentials.resolve(call) {
            Ok(token) if providerhttp::is_header_safe_credential(token.reveal()) => token,
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "X credential unavailable or unsafe",
                );
            }
        };
        let request =
            providerhttp::ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Bearer {}", token.reveal()));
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
                "X response included a credential",
            );
        }
        if status == 429 {
            return retry(FailureKind::RateLimit, delay);
        }
        if status == 408 || status >= 500 {
            return retry(FailureKind::Availability, delay);
        }
        if status == 404 && operation != "searchRecentPosts" {
            return failed(
                "notFound",
                FailureKind::NotFound,
                "X resource was not found",
            );
        }
        if status != 200 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "X rejected the HTTP request",
            );
        }
        let body = match body {
            Ok(bytes) => bytes,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "X response exceeded the configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        let document = serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(&body));
        if let Ok(fields) = document {
            if operation != "searchRecentPosts" {
                match lookup_problem(&fields, operation == "getUser") {
                    Some(Some(FailureKind::NotFound)) => {
                        return failed(
                            "notFound",
                            FailureKind::NotFound,
                            "X did not expose the requested resource",
                        );
                    }
                    Some(Some(kind)) => {
                        return failed(
                            "providerRejected",
                            kind,
                            "X restricted access to the requested resource",
                        );
                    }
                    None => {
                        return failed(
                            "invalidResponse",
                            FailureKind::Protocol,
                            "X returned invalid lookup metadata",
                        );
                    }
                    Some(None) => {}
                }
            }
            if let Some(output) = project(&fields) {
                return QueryAttempt::branch("found", output, Receipt::default(), None);
            }
        }
        failed(
            "invalidResponse",
            FailureKind::Protocol,
            "X returned invalid metadata",
        )
    }
}
fn valid_id(value: &str) -> bool {
    (1..=20).contains(&value.len())
        && !value.starts_with('0')
        && value.bytes().all(|c| c.is_ascii_digit())
}
fn valid_username(value: &str) -> bool {
    (1..=15).contains(&value.len())
        && value
            .bytes()
            .all(|c| c.is_ascii_alphanumeric() || c == b'_')
}
fn search_path(input: &SearchRecentPostsInput) -> Option<String> {
    if input.query.trim().is_empty()
        || input.query.len() > 4096
        || input.next_token.len() > 2048
        || (input.max_results != 0 && !(10..=100).contains(&input.max_results))
    {
        return None;
    }
    let mut params =
        std::collections::BTreeMap::from([("query".into(), vec![input.query.clone()])]);
    if input.max_results != 0 {
        params.insert("max_results".into(), vec![input.max_results.to_string()]);
    }
    if !input.next_token.is_empty() {
        params.insert("next_token".into(), vec![input.next_token.clone()]);
    }
    Some(format!(
        "/tweets/search/recent?{}",
        providerhttp::encode_query_values(&params)
    ))
}
fn field<T: DeserializeOwned>(object: &ProviderFields, name: &str) -> Option<Option<T>> {
    object
        .0
        .get(name)
        .map(|raw| serde_json::from_str(raw.get()).ok())
        .unwrap_or(Some(None))
}
fn lookup_problem(document: &ProviderFields, user: bool) -> Option<Option<FailureKind>> {
    let errors = field::<Vec<Option<ProviderFields>>>(document, "errors")?.unwrap_or_default();
    let mut selected = None;
    for error in errors.into_iter().flatten() {
        let kind = field::<String>(&error, "type")?.unwrap_or_default();
        let reason = kind
            .strip_prefix("https://api.x.com/2/problems/")
            .or_else(|| kind.strip_prefix("https://api.twitter.com/2/problems/"));
        if user && selected.is_some() {
            continue;
        }
        match reason {
            Some("resource-not-found") => selected = Some(FailureKind::NotFound),
            Some("not-authorized-for-resource" | "client-forbidden") if selected.is_none() => {
                selected = Some(FailureKind::ProviderRejection)
            }
            _ => {}
        }
    }
    if field::<ProviderFields>(document, "data")?.is_some() {
        return Some(None);
    }
    Some(selected)
}
fn user(document: &ProviderFields, username: &str) -> Option<UserMetadata> {
    let data = field::<ProviderFields>(document, "data")??;
    let user = UserMetadata {
        id: field::<String>(&data, "id")??,
        name: field::<String>(&data, "name")??,
        username: field::<String>(&data, "username")??,
    };
    (valid_id(&user.id)
        && !user.name.trim().is_empty()
        && user.username.to_lowercase().replace('ſ', "s") == username.to_ascii_lowercase())
    .then_some(user)
}
fn post(data: &ProviderFields) -> Option<PostMetadata> {
    let post = PostMetadata {
        id: field::<String>(data, "id")??,
        text: field::<String>(data, "text")??,
    };
    (valid_id(&post.id) && !post.text.trim().is_empty()).then_some(post)
}
fn page(document: &ProviderFields) -> Option<PostPage> {
    let meta = field::<ProviderFields>(document, "meta")??;
    let rows = field::<Vec<ProviderFields>>(document, "data")?.unwrap_or_default();
    let count = field::<i64>(&meta, "result_count")?.unwrap_or_default();
    if usize::try_from(count).ok()? != rows.len() {
        return None;
    }
    Some(PostPage {
        data: rows.iter().map(post).collect::<Option<_>>()?,
        next_token: field::<String>(&meta, "next_token")?.unwrap_or_default(),
    })
}
