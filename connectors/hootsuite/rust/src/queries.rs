// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, DispatchError, generated_definitions as definitions, models::*};
use chrono::{DateTime, TimeDelta};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp::ProviderHttpError,
};
use serde::Serialize;
use serde_json::Value;
use std::sync::Arc;

/// Read visible social profiles using a bound Hootsuite connection.
pub struct ListSocialProfilesOperation(pub(crate) Arc<Client>);

impl Query for ListSocialProfilesOperation {
    type Input = ListSocialProfilesInput;
    type Output = SocialProfilesPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListSocialProfiles::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listSocialProfiles",
            "/v1/socialProfiles",
            "listed",
            |document| {
                let profiles = document.get("data")?.as_array()?;
                if profiles.len() > 1000 {
                    return None;
                }
                let profiles = profiles
                    .iter()
                    .map(|profile| {
                        Some(SocialProfile {
                            id: required_text(profile, "id")?.into(),
                            network_type: required_text(profile, "type")?.into(),
                            username: required_text(profile, "socialNetworkUsername")?.into(),
                        })
                    })
                    .collect::<Option<Vec<_>>>()?;
                Some(SocialProfilesPage { profiles })
            },
        )
    }
}

/// Read one outbound message using a bound Hootsuite connection.
pub struct GetMessageOperation(pub(crate) Arc<Client>);

impl Query for GetMessageOperation {
    type Input = GetMessageInput;
    type Output = OutboundMessage;
    fn definition(&self) -> QueryDefinition {
        definitions::GetMessage::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !numeric_message_id(&input.id) {
            return failed(
                "getMessage",
                "defect",
                FailureKind::Validation,
                "Hootsuite message ID is invalid",
            );
        }
        self.0.read(
            call,
            "getMessage",
            &format!("/v1/messages/{}", input.id),
            "found",
            |document| {
                let message = message(document.get("data")?)?;
                (message.id == input.id).then_some(message)
            },
        )
    }
}

/// Read a page of scheduled outbound messages.
pub struct ListScheduledPostsOperation(pub(crate) Arc<Client>);

impl Query for ListScheduledPostsOperation {
    type Input = ListScheduledPostsInput;
    type Output = ScheduledPostsPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListScheduledPosts::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = scheduled_path(input) else {
            return failed(
                "listScheduledPosts",
                "defect",
                FailureKind::Validation,
                "Scheduled post interval or filter is invalid",
            );
        };
        self.0
            .read(call, "listScheduledPosts", &path, "listed", |document| {
                let entries = document.get("data")?.as_array()?;
                let cursor = optional_text(
                    optional_object(optional_object(document, "metadata")?, "cursor")?,
                    "next",
                )?;
                if entries.len() > 100 || cursor.len() > 4096 || !safe_query_value(cursor) {
                    return None;
                }
                let posts = entries
                    .iter()
                    .map(|entry| {
                        let message = message(entry)?;
                        (message.state == "SCHEDULED" && !message.scheduled_send_time.is_empty())
                            .then_some(ScheduledPost {
                                id: message.id,
                                state: message.state,
                                social_profile_id: message.social_profile_id,
                                scheduled_send_time: message.scheduled_send_time,
                            })
                    })
                    .collect::<Option<Vec<_>>>()?;
                Some(ScheduledPostsPage {
                    posts,
                    next_cursor: cursor.into(),
                })
            })
    }
}

/// Build the profile query Step for a named Hootsuite connection.
pub fn new_list_social_profiles_step<I>(
    config: QueryStepConfig<I, ListSocialProfilesOperation>,
) -> Result<QueryStep<I, ListSocialProfilesOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

/// Build the outbound message query Step for a named Hootsuite connection.
pub fn new_get_message_step<I>(
    config: QueryStepConfig<I, GetMessageOperation>,
) -> Result<QueryStep<I, GetMessageOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

/// Build the scheduled posts query Step for a named Hootsuite connection.
pub fn new_list_scheduled_posts_step<I>(
    config: QueryStepConfig<I, ListScheduledPostsOperation>,
) -> Result<QueryStep<I, ListScheduledPostsOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

impl Client {
    fn read<O: Default + Serialize>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: &str,
        success: &str,
        decode: impl FnOnce(&Value) -> Option<O>,
    ) -> QueryAttempt<O> {
        let failure = |kind, message: &str| Failure::new(kind, "hootsuite", operation, message);
        let branch = |route, kind, message| failed(operation, route, kind, message);
        let response = match self.send(call, "GET", path) {
            Ok(response) => response,
            Err(DispatchError::Credential) => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Connection credentials are unavailable or invalid",
                );
            }
            Err(DispatchError::Request) => {
                return QueryAttempt::retry(
                    failure(FailureKind::Transport, "Hootsuite request failed"),
                    0.0,
                );
            }
        };
        match response.status {
            429 => {
                return QueryAttempt::retry(
                    failure(FailureKind::RateLimit, "Hootsuite rate limited the request"),
                    response.delay,
                );
            }
            408 | 500.. => {
                return QueryAttempt::retry(
                    failure(
                        FailureKind::Availability,
                        "Hootsuite is temporarily unavailable",
                    ),
                    response.delay,
                );
            }
            404 if operation == "getMessage" => {
                return branch(
                    "notFound",
                    FailureKind::ProviderRejection,
                    "Hootsuite message does not exist",
                );
            }
            200 => {}
            status => {
                return QueryAttempt::branch(
                    "providerRejected",
                    O::default(),
                    Receipt::default(),
                    Some(failure(
                        FailureKind::ProviderRejection,
                        &format!("Hootsuite rejected HTTP {status}"),
                    )),
                );
            }
        }
        let body = match response.body {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return branch(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Hootsuite response exceeded the configured limit",
                );
            }
            Err(_) => {
                return QueryAttempt::retry(
                    failure(FailureKind::Transport, "Hootsuite response was interrupted"),
                    0.0,
                );
            }
        };
        let decoded = serde_json::from_slice::<Value>(&body).ok();
        if decoded
            .as_ref()
            .is_some_and(|document| response.credentials.contains_secret(document))
        {
            return branch(
                "defect",
                FailureKind::Authentication,
                "Hootsuite response contained credential material",
            );
        }
        match decoded.as_ref().and_then(decode) {
            Some(value) => QueryAttempt::branch(success, value, Receipt::default(), None),
            None => branch(
                "invalidResponse",
                FailureKind::Protocol,
                "Hootsuite returned invalid response metadata",
            ),
        }
    }
}

pub(crate) fn numeric_message_id(id: &str) -> bool {
    (1..=40).contains(&id.len()) && id.bytes().all(|byte| byte.is_ascii_digit())
}

pub(crate) fn require_provider(provider: &str) -> Result<(), ValidationError> {
    if provider != "hootsuite" {
        return Err(ValidationError::new(
            "Hootsuite connection provider differs",
        ));
    }
    Ok(())
}

fn scheduled_path(input: &ListScheduledPostsInput) -> Option<String> {
    let start = utc_time(&input.start_time)?;
    let end = utc_time(&input.end_time)?;
    if (start.timestamp() == -62_135_596_800 && start.timestamp_subsec_nanos() == 0)
        || end <= start
        || end - start > TimeDelta::days(28)
        || input.cursor.len() > 4096
        || !safe_query_value(&input.cursor)
        || input.social_profile_id.len() > 40
        || !safe_query_value(&input.social_profile_id)
    {
        return None;
    }
    let mut query = form_urlencoded::Serializer::new(String::new());
    if !input.cursor.is_empty() {
        query.append_pair("cursor", &input.cursor);
    }
    query
        .append_pair("endTime", &input.end_time)
        .append_pair("limit", "100");
    if !input.social_profile_id.is_empty() {
        query.append_pair("socialProfileIds", &input.social_profile_id);
    }
    query
        .append_pair("startTime", &input.start_time)
        .append_pair("state", "SCHEDULED");
    Some(format!("/v1/messages?{}", query.finish()))
}

pub(crate) fn utc_time(input: &str) -> Option<DateTime<chrono::FixedOffset>> {
    if input.as_bytes().get(10) != Some(&b'T') || !input.ends_with('Z') {
        return None;
    }
    DateTime::parse_from_rfc3339(input)
        .ok()
        .filter(|time| time.timestamp_subsec_nanos() < 1_000_000_000)
}

fn safe_query_value(input: &str) -> bool {
    !input.bytes().any(|byte| byte < 0x20 || byte == 0x7f)
}

fn message(value: &Value) -> Option<OutboundMessage> {
    Some(OutboundMessage {
        id: required_text(value, "id")?.into(),
        state: required_text(value, "state")?.into(),
        social_profile_id: required_text(value.get("socialProfile")?, "id")?.into(),
        scheduled_send_time: optional_text(value, "scheduledSendTime")?.into(),
    })
}
fn required_text<'a>(value: &'a Value, field: &str) -> Option<&'a str> {
    value.get(field)?.as_str().filter(|value| !value.is_empty())
}
fn optional_text<'a>(value: &'a Value, field: &str) -> Option<&'a str> {
    match value.get(field) {
        None | Some(Value::Null) => Some(""),
        Some(value) => value.as_str(),
    }
}
fn optional_object<'a>(value: &'a Value, field: &str) -> Option<&'a Value> {
    match value.get(field) {
        None | Some(Value::Null) => Some(&Value::Null),
        Some(value) if value.is_object() => Some(value),
        _ => None,
    }
}

fn failed<O: Default>(
    operation: &str,
    route: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<O> {
    QueryAttempt::branch(
        route,
        O::default(),
        Receipt::default(),
        Some(Failure::new(kind, "hootsuite", operation, message)),
    )
}
