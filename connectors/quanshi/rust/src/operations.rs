// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, room_response::*};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use ring::{
    digest,
    rand::{SecureRandom, SystemRandom},
};
use std::{
    sync::Arc,
    time::{SystemTime, UNIX_EPOCH},
};

/// Query the provider for the room list.
pub struct ListRoomsOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
}
impl ListRoomsOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self::with_signing_sources(client, SystemTime::now, || {
            let mut bytes = [0; 16];
            SystemRandom::new().fill(&mut bytes).ok()?;
            Some(bytes)
        })
    }
    /// Bind token-signing inputs, resolving a fresh timestamp and nonce on each attempt.
    pub fn with_signing_sources(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
        nonce: impl Fn() -> Option<[u8; 16]> + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
            nonce: Arc::new(nonce),
        }
    }

    fn fetch(
        &self,
        request: providerhttp::ProviderHttpRequest,
    ) -> Result<Vec<u8>, Box<QueryAttempt<ListRoomsOutput>>> {
        let mut response = self.client.http.send_traced(&request).map_err(|_| {
            Box::new(retry(
                FailureKind::Availability,
                "Provider request failed",
                0.0,
            ))
        })?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match response.status() {
            200 => {}
            429 => {
                return Err(Box::new(retry(
                    FailureKind::RateLimit,
                    "Provider rate limit",
                    delay,
                )));
            }
            408 | 500.. => {
                return Err(Box::new(retry(
                    FailureKind::Availability,
                    "Provider unavailable",
                    delay,
                )));
            }
            _ => {}
        }
        let body = providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes)
            .map_err(|error| {
            Box::new(match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) => failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeded configured limit",
                ),
                _ => retry(FailureKind::Availability, "Response interrupted", 0.0),
            })
        })?;
        if response.status() != 200 {
            let kind = match response.status() {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            return Err(Box::new(failed(
                "providerRejected",
                kind,
                "Quanshi rejected the request",
            )));
        }
        Ok(body)
    }
}
impl Query for ListRoomsOperation {
    type Input = ListRoomsInput;
    type Output = ListRoomsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListRooms::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_credential(credentials.app_id.reveal())
                    && valid_credential(credentials.app_secret.reveal()) =>
            {
                credentials
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid connection credentials",
                );
            }
        };
        let Some(nonce) = (self.nonce)() else {
            return retry(FailureKind::Availability, "Request nonce unavailable", 0.0);
        };
        let now = (self.clock)();
        let millis = match now.duration_since(UNIX_EPOCH) {
            Ok(d) => d.as_millis() as i128,
            Err(e) => -(e.duration().as_nanos() as i128 + 999_999) / 1_000_000,
        };
        let nonce = hex(&nonce);
        let timestamp = millis.to_string();
        let mut signature = digest::Context::new(&digest::SHA1_FOR_LEGACY_USE_ONLY);
        for field in [
            credentials.app_secret.reveal(),
            nonce.as_str(),
            timestamp.as_str(),
        ] {
            signature.update(field.as_bytes());
        }
        let token_request = providerhttp::ProviderHttpRequest::new(
            "POST",
            format!("{}/eventopenapi/token/v2/create", self.client.origin),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .header("Appid", credentials.app_id.reveal())
        .header("Nonce", nonce)
        .header("Curtime", timestamp)
        .header("Checksum", hex(signature.finish().as_ref()))
        .body(b"{}".to_vec());
        let body = match self.fetch(token_request) {
            Ok(body) => body,
            Err(outcome) => return *outcome,
        };
        let (token, user_id) = match authorization_data(&body) {
            Ok(data) => data,
            Err(outcome) => return *outcome,
        };
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            format!("{}/confopenapi/room/list", self.client.origin),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .header("Token", &token)
        .body(
            serde_json::json!({"userId":user_id})
                .to_string()
                .into_bytes(),
        );
        match self.fetch(request) {
            Ok(body) => rooms(
                &body,
                &[
                    credentials.app_id.reveal(),
                    credentials.app_secret.reveal(),
                    &token,
                ],
            )
            .unwrap_or_else(|outcome| *outcome),
            Err(outcome) => *outcome,
        }
    }
}
fn valid_credential(text: &str) -> bool {
    !text.is_empty() && text.len() <= 512 && text.bytes().all(|b| (33..127).contains(&b))
}
fn hex(bytes: &[u8]) -> String {
    use std::fmt::Write;
    let mut output = String::with_capacity(bytes.len() * 2);
    for byte in bytes {
        write!(output, "{byte:02x}").expect("String formatting cannot fail");
    }
    output
}
type ResponseDecision = Box<QueryAttempt<ListRoomsOutput>>;
fn provider_rejection(code: i64) -> ResponseDecision {
    let kind = match code {
        9004 => FailureKind::Authentication,
        9020 => FailureKind::Authorization,
        _ => FailureKind::ProviderRejection,
    };
    Box::new(failed(
        "providerRejected",
        kind,
        "Quanshi rejected the request",
    ))
}
fn authorization_data(body: &[u8]) -> Result<(String, i64), ResponseDecision> {
    let reply: TokenEnvelope = decode(body).ok_or_else(invalid)?;
    let code = reply.code.ok_or_else(invalid)?;
    if code != 200 {
        return Err(provider_rejection(code));
    }
    let data = reply.data.ok_or_else(invalid)?;
    if !valid_credential(&data.token) || data.user_id <= 0 {
        return Err(invalid());
    }
    Ok((data.token, data.user_id))
}
fn rooms(body: &[u8], secrets: &[&str]) -> Result<QueryAttempt<ListRoomsOutput>, ResponseDecision> {
    let reply: RoomEnvelope = decode(body).ok_or_else(invalid)?;
    let status = reply.status.ok_or_else(invalid)?;
    if status != 0 {
        return Err(provider_rejection(status));
    }
    let entries = reply
        .result
        .and_then(|data| data.rooms)
        .ok_or_else(invalid)?;
    if entries.len() > 1000 {
        return Err(invalid());
    }
    let mut rooms = Vec::with_capacity(entries.len());
    for room in entries {
        let status = room.status.ok_or_else(invalid)?;
        if room.id <= 0
            || room.name.is_empty()
            || room.name.len() > 512
            || room.capacity < 0
            || secrets.iter().any(|value| room.name.contains(value))
        {
            return Err(invalid());
        }
        rooms.push(RoomSummary {
            id: room.id,
            name: room.name,
            capacity: room.capacity,
            status,
        });
    }
    Ok(QueryAttempt::branch(
        "listed",
        ListRoomsOutput { rooms },
        Receipt::default(),
        None,
    ))
}
fn invalid() -> ResponseDecision {
    Box::new(failed(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Quanshi response",
    ))
}
/// Bind the room list query to its manifest retry defaults and application branches.
pub fn new_list_rooms_step<I>(
    config: QueryStepConfig<I, ListRoomsOperation>,
) -> Result<QueryStep<I, ListRoomsOperation>, ValidationError> {
    if config.connection.provider != "quanshi" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListRoomsOutput> {
    QueryAttempt::branch(
        branch,
        ListRoomsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "quanshi", "listRooms", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListRoomsOutput> {
    QueryAttempt::retry(Failure::new(kind, "quanshi", "listRooms", message), delay)
}
