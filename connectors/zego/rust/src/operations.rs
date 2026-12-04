// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, room_response::RoomResponse};

use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use md5::{Digest, Md5};
use std::{
    sync::Arc,
    time::{SystemTime, UNIX_EPOCH},
};

/// Read the member count of one ZIM room.
pub struct GetRoomUserCountOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    nonce: Arc<dyn Fn() -> Option<[u8; 8]> + Send + Sync>,
}
impl GetRoomUserCountOperation {
    /// Bind a clock and a fresh eight-byte nonce source for each signed request.
    pub fn with_signing_sources(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
        nonce: impl Fn() -> Option<[u8; 8]> + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
            nonce: Arc::new(nonce),
        }
    }
}

impl Query for GetRoomUserCountOperation {
    type Input = GetRoomUserCountInput;
    type Output = GetRoomUserCountOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetRoomUserCount::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let room_id = &input.room_id;
        if !(1..=32).contains(&room_id.len())
            || !room_id.bytes().all(|byte| {
                byte.is_ascii_alphanumeric() || b"!#$%&()+-:;<=>?@[]^_{}|~.".contains(&byte)
            })
        {
            return failed("defect", FailureKind::Validation, "Zego roomId is invalid");
        }
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if credentials
                    .app_id
                    .parse::<u32>()
                    .is_ok_and(|id| id > 0 && id.to_string() == credentials.app_id)
                    && valid_credential(credentials.server_secret.reveal(), 1024) =>
            {
                credentials
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Zego app credentials are unavailable or invalid",
                );
            }
        };
        let Some(bytes) = (self.nonce)() else {
            return retry(
                FailureKind::Availability,
                "ZEGO nonce generation failed",
                0.0,
            );
        };
        let nonce = hex::encode(bytes);
        let timestamp = match (self.clock)().duration_since(UNIX_EPOCH) {
            Ok(elapsed) => i128::from(elapsed.as_secs()),
            Err(earlier) => -(earlier.duration().as_nanos().div_ceil(1_000_000_000) as i128),
        };
        let signature = hex::encode(Md5::digest(format!(
            "{}{nonce}{}{timestamp}",
            credentials.app_id,
            credentials.server_secret.reveal()
        )));
        let query = form_urlencoded::Serializer::new(String::new())
            .append_pair("Action", "QueryRoomUserList")
            .append_pair("AppId", &credentials.app_id)
            .append_pair("Limit", "1")
            .append_pair("RoomId", room_id)
            .append_pair("Signature", &signature)
            .append_pair("SignatureNonce", &nonce)
            .append_pair("SignatureVersion", "2.0")
            .append_pair("Timestamp", &timestamp.to_string())
            .finish()
            .replace("%7E", "~");
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("https://zim-api.zego.im/?{query}"),
        )
        .header("Accept", "application/json");
        let mut response = match self.client.http.send_traced(&request) {
            Ok(v) => v,
            Err(_) => {
                return retry(FailureKind::Availability, "ZEGO room query failed", 0.0);
            }
        };
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            (self.clock)(),
        );
        let status = response.status();
        match status {
            408 | 429 | 500.. => {
                return if status == 429 {
                    retry(
                        FailureKind::RateLimit,
                        "Zego rate limited the request",
                        delay,
                    )
                } else {
                    retry(
                        FailureKind::Availability,
                        "ZEGO room service is temporarily unavailable",
                        delay,
                    )
                };
            }
            200 => {}
            _ => {
                let kind = match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                };
                return failed(
                    "providerRejected",
                    kind,
                    &format!("ZEGO rejected room query with HTTP {status}"),
                );
            }
        }
        let body =
            match providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes) {
                Ok(body) => body,
                Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                    return failed(
                        "invalidResponse",
                        FailureKind::ResponseTooLarge,
                        "Zego response exceeded the configured limit",
                    );
                }
                Err(_) => {
                    return retry(
                        FailureKind::Availability,
                        "Zego response was interrupted",
                        0.0,
                    );
                }
            };
        decode_room_count(&body).unwrap_or_else(|| {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "ZEGO returned invalid room count data",
            )
        })
    }
}
/// Bind the room member count query to its manifest retry defaults and application branches.
pub fn new_get_room_user_count_step<I>(
    config: QueryStepConfig<I, GetRoomUserCountOperation>,
) -> Result<QueryStep<I, GetRoomUserCountOperation>, ValidationError> {
    if config.connection.provider != "zego" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn decode_room_count(body: &[u8]) -> Option<QueryAttempt<GetRoomUserCountOutput>> {
    let response = RoomResponse::decode(body)?;
    Some(match response.code? {
        660300006 => retry(FailureKind::RateLimit, "ZEGO room query rate limit", 0.0),
        660300007 | 100000004 => retry(
            FailureKind::Availability,
            "ZEGO room query unavailable",
            0.0,
        ),
        0 => QueryAttempt::branch(
            "found",
            GetRoomUserCountOutput {
                count: response.count.filter(|n| *n >= 0)?,
            },
            Receipt::default(),
            None,
        ),
        _ => failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            "ZEGO rejected the room query",
        ),
    })
}

fn valid_credential(value: &str, limit: usize) -> bool {
    !value.is_empty()
        && value.len() <= limit
        && value.bytes().all(|byte| (33..=126).contains(&byte))
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<GetRoomUserCountOutput> {
    QueryAttempt::branch(
        branch,
        GetRoomUserCountOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "zego", "getRoomUserCount", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetRoomUserCountOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "zego", "getRoomUserCount", message),
        delay,
    )
}
