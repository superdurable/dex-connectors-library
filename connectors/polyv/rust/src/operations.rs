// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// List live channel IDs available to the account.
pub struct ListChannelsOperation(pub(crate) Arc<Client>);
impl Query for ListChannelsOperation {
    type Input = ListChannelsInput;
    type Output = ListChannelsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListChannels::definition()
    }
    fn invoke(&self, call: &Call<'_>, _input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "polyv", "listChannels", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                ListChannelsOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, delay| QueryAttempt::retry(failure(kind, "Polyv request failed"), delay);
        let account = match self.0.account(call) {
            Ok(account) => account,
            Err(kind) => return failed("defect", kind, "Polyv credentials unavailable"),
        };
        let mut response = match self.0.list(&account) {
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
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeded configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Availability, 0.0),
        };
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    403 => FailureKind::Authorization,
                    401 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "Polyv rejected the lookup",
            );
        }
        let invalid = || {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Polyv channel list",
            )
        };
        let Some((code, message, wire)) = read_envelope(&body) else {
            return invalid();
        };
        if code != 200 {
            let kind = match message.as_str() {
                "qps exceeds number of calls" => return retry(FailureKind::RateLimit, delay),
                "invalid signature." | "need to login" => FailureKind::Authentication,
                "access forbidden" => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            return failed(
                "providerRejected",
                kind,
                "Polyv rejected the signed request",
            );
        }
        let Some(channels) = channel_tokens(&wire) else {
            return invalid();
        };
        let mut channel_ids = Vec::with_capacity(channels.len());
        for raw in channels {
            let Some(id) = decimal_identifier(raw.get()) else {
                return invalid();
            };
            if id.contains(account.app_secret.reveal()) {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Provider returned the connection credential",
                );
            }
            channel_ids.push(id);
        }
        QueryAttempt::branch(
            "listed",
            ListChannelsOutput { channel_ids },
            Receipt::default(),
            None,
        )
    }
}
/// Bind the listChannels Query to the provider connection and its branch targets.
pub fn new_list_channels_step<Input>(
    config: QueryStepConfig<Input, ListChannelsOperation>,
) -> Result<QueryStep<Input, ListChannelsOperation>, ValidationError> {
    if config.connection.provider != "polyv" {
        return Err(ValidationError::new("Polyv provider differs"));
    }
    QueryStep::new(config)
}

fn read_envelope(body: &[u8]) -> Option<(i64, String, ProviderFields)> {
    let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = serde_json::from_str(wire.0.get("code")?.get()).ok()?;
    let message = wire
        .0
        .get("message")
        .map(|raw| serde_json::from_str::<Option<String>>(raw.get()))
        .transpose()
        .ok()?
        .flatten()
        .unwrap_or_default();
    Some((code, message, wire))
}
fn channel_tokens(wire: &ProviderFields) -> Option<Vec<Box<serde_json::value::RawValue>>> {
    let data: ProviderFields = serde_json::from_str(wire.0.get("data")?.get()).ok()?;
    serde_json::from_str(data.0.get("channels")?.get()).ok()
}
fn decimal_identifier(value: &str) -> Option<String> {
    let id: String = if value.starts_with('"') {
        serde_json::from_str(value).ok()?
    } else {
        value.to_owned()
    };
    (!id.is_empty() && id.len() <= 64 && id.bytes().all(|b| b.is_ascii_digit())).then_some(id)
}
