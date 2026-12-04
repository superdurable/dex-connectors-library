// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions as definitions, models::*};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError, providerhttp,
};
use regex::Regex;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    collections::BTreeMap,
    sync::{Arc, LazyLock},
    time::SystemTime,
};

/// Overwrite properties for a user in one Heap environment.
pub struct SetUserPropertiesOperation(pub(crate) Arc<Client>);
impl Mutation for SetUserPropertiesOperation {
    type Input = SetUserPropertiesInput;
    type Output = UserPropertiesResult;
    fn definition(&self) -> MutationDefinition {
        definitions::SetUserProperties::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(format!("{:x}", Sha256::digest(call_id.as_str().as_bytes())))
    }
    fn invoke(&self, _: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !valid_name(&input.identity, 255)
            || !valid_properties(input.properties.as_ref(), "setUserProperties")
        {
            return invalid("setUserProperties");
        }
        let document =
            json!({"app_id":self.0.app_id,"identity":input.identity,"properties":input.properties});
        self.0.write(
            "setUserProperties",
            "/api/add_user_properties",
            "accepted",
            document,
            UserPropertiesResult { accepted: true },
        )
    }
}
/// Bind setUserProperties to a named Heap connection and validate its branch targets.
pub fn new_set_user_properties_step<I>(
    config: MutationStepConfig<I, SetUserPropertiesOperation>,
) -> Result<MutationStep<I, SetUserPropertiesOperation>, ValidationError> {
    if config.connection.provider != "heap" {
        return Err(ValidationError::new("Heap connection provider differs"));
    }
    MutationStep::new(config)
}

/// Overwrite properties for an account in one Heap environment.
pub struct SetAccountPropertiesOperation(pub(crate) Arc<Client>);
impl Mutation for SetAccountPropertiesOperation {
    type Input = SetAccountPropertiesInput;
    type Output = AccountPropertiesResult;
    fn definition(&self) -> MutationDefinition {
        definitions::SetAccountProperties::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(format!("{:x}", Sha256::digest(call_id.as_str().as_bytes())))
    }
    fn invoke(&self, _: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !valid_name(&input.account_id, 255)
            || !valid_properties(input.properties.as_ref(), "setAccountProperties")
        {
            return invalid("setAccountProperties");
        }
        let document = json!({"app_id":self.0.app_id,"account_id":input.account_id,"properties":input.properties});
        self.0.write(
            "setAccountProperties",
            "/api/add_account_properties",
            "accepted",
            document,
            AccountPropertiesResult { accepted: true },
        )
    }
}
/// Bind setAccountProperties to a named Heap connection and validate its branch targets.
pub fn new_set_account_properties_step<I>(
    config: MutationStepConfig<I, SetAccountPropertiesOperation>,
) -> Result<MutationStep<I, SetAccountPropertiesOperation>, ValidationError> {
    if config.connection.provider != "heap" {
        return Err(ValidationError::new("Heap connection provider differs"));
    }
    MutationStep::new(config)
}

/// Send an event using the same Heap deduplication key on every retry of a Dex call.
pub struct TrackEventOperation(pub(crate) Arc<Client>);
impl Mutation for TrackEventOperation {
    type Input = TrackEventInput;
    type Output = EventTracked;
    fn definition(&self) -> MutationDefinition {
        definitions::TrackEvent::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(format!("{:x}", Sha256::digest(call_id.as_str().as_bytes())))
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !valid_name(&input.identity, 255)
            || !valid_properties(input.properties.as_ref(), "trackEvent")
            || !valid_name(&input.event, 1024)
            || !valid_timestamp(&input.timestamp)
        {
            return invalid("trackEvent");
        }
        let mut document = json!({"app_id":self.0.app_id,"identity":input.identity,"event":input.event,"idempotency_key":call.idempotency_key.as_str()});
        if !input.timestamp.is_empty() {
            document["timestamp"] = json!(input.timestamp);
        }
        if let Some(properties) = input.properties.as_ref().filter(|p| !p.is_empty()) {
            document["properties"] = json!(properties);
        }
        self.0.write(
            "trackEvent",
            "/api/track",
            "tracked",
            document,
            EventTracked { accepted: true },
        )
    }
}
/// Bind trackEvent to a named Heap connection and validate its branch targets.
pub fn new_track_event_step<I>(
    config: MutationStepConfig<I, TrackEventOperation>,
) -> Result<MutationStep<I, TrackEventOperation>, ValidationError> {
    if config.connection.provider != "heap" {
        return Err(ValidationError::new("Heap connection provider differs"));
    }
    MutationStep::new(config)
}

impl Client {
    fn write<O: Default>(
        &self,
        operation: &str,
        path: &str,
        success: &str,
        document: Value,
        accepted: O,
    ) -> MutationAttempt<O> {
        // Heap enforces the size of the escaped JSON sent by the Go connector.
        let body = document
            .to_string()
            .replace('&', "\\u0026")
            .replace('<', "\\u003c")
            .replace('>', "\\u003e")
            .replace('\u{2028}', "\\u2028")
            .replace('\u{2029}', "\\u2029")
            .into_bytes();
        if body.len() > 65536 {
            return invalid(operation);
        }
        let retry = |kind, delay| {
            MutationAttempt::retry(
                Failure::new(kind, "heap", operation, "Heap write could not be confirmed"),
                delay,
            )
        };
        let mut response = match self.post(path, body) {
            Ok(response) => response,
            Err(kind) => return retry(kind, 0.0),
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if status == 429 {
            return retry(FailureKind::RateLimit, delay);
        }
        if status == 408 || status >= 500 {
            return retry(FailureKind::Availability, delay);
        }
        if status != 200 {
            if matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
                && (operation == "setUserProperties"
                    || providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
                        .is_ok_and(|bytes| confirmed_refusal(&bytes)))
            {
                return MutationAttempt::branch(
                    "providerRejected",
                    O::default(),
                    Receipt::default(),
                    Some(Failure::new(
                        FailureKind::ProviderRejection,
                        "heap",
                        operation,
                        format!("Heap rejected HTTP {status}"),
                    )),
                );
            }
            return retry(FailureKind::Availability, delay);
        }
        match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(_) => MutationAttempt::branch(success, accepted, Receipt::default(), None),
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                retry(FailureKind::ResponseTooLarge, 0.0)
            }
            Err(_) => retry(FailureKind::Transport, 0.0),
        }
    }
}
fn invalid<O: Default>(name: &str) -> MutationAttempt<O> {
    MutationAttempt::branch(
        "defect",
        O::default(),
        Receipt::default(),
        Some(Failure::new(
            FailureKind::Validation,
            "heap",
            name,
            "Invalid Heap input",
        )),
    )
}
fn valid_name(text: &str, limit: usize) -> bool {
    !text.trim().is_empty() && text.len() <= limit
}
fn valid_properties(properties: Option<&BTreeMap<String, String>>, operation: &str) -> bool {
    let Some(properties) = properties.filter(|p| !p.is_empty()) else {
        return operation == "trackEvent";
    };
    properties.len() <= 50
        && properties.iter().all(|(key, value)| {
            valid_name(key, 1023)
                && value.len() < 1024
                && match operation {
                    "setUserProperties" => !key.eq_ignore_ascii_case("id"),
                    "trackEvent" => {
                        !matches!(key.as_str(), "user_id" | "session_id" | "screen_name")
                    }
                    _ => true,
                }
        })
}
fn valid_timestamp(timestamp: &str) -> bool {
    if timestamp.is_empty() {
        return true;
    }
    static PATTERN: LazyLock<Regex> = LazyLock::new(|| {
        Regex::new(r"\A([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))\z").expect("constant timestamp expression")
    });
    let Some(captures) = PATTERN.captures(timestamp) else {
        return false;
    };
    let number = |index: usize| {
        captures.get(index).map_or(0, |m| {
            m.as_str().parse::<u32>().expect("bounded decimal digits")
        })
    };
    let year = number(1);
    let days = match number(2) {
        2 if year.is_multiple_of(4) && (!year.is_multiple_of(100) || year.is_multiple_of(400)) => {
            29
        }
        2 => 28,
        4 | 6 | 9 | 11 => 30,
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        _ => return false,
    };
    (1..=days).contains(&number(3))
        && number(4) < 24
        && number(5) < 60
        && number(6) < 60
        && number(7) <= 24
        && number(8) <= 60
}
fn confirmed_refusal(body: &[u8]) -> bool {
    let Ok(Value::Object(fields)) = serde_json::from_str::<Value>(&String::from_utf8_lossy(body))
    else {
        return false;
    };
    fields.len() == 1
        && fields.iter().any(|(key, value)| {
            key.eq_ignore_ascii_case("error") && value.as_str().is_some_and(|s| !s.is_empty())
        })
}
