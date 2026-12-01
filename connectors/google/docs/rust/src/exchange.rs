// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;

pub(super) struct Session<'a> {
    connection: &'a Connection,
    credentials: Vec<Credentials>,
}
pub(super) struct Exchange {
    pub status: u16,
    pub body: Option<Vec<u8>>,
    pub delay: f64,
    request_id: String,
}
impl Exchange {
    pub fn success(&self) -> bool {
        (200..300).contains(&self.status)
    }
    pub fn kind(&self) -> FailureKind {
        match self.status {
            401 => FailureKind::Authentication,
            403 if is_quota_reason(self.body.as_deref().unwrap_or_default()) => {
                FailureKind::RateLimit
            }
            403 => FailureKind::Authorization,
            404 => FailureKind::NotFound,
            409 => FailureKind::Conflict,
            429 => FailureKind::RateLimit,
            408 | 500.. => FailureKind::Availability,
            _ => FailureKind::ProviderRejection,
        }
    }
    pub fn retryable(&self) -> bool {
        matches!(
            self.kind(),
            FailureKind::RateLimit | FailureKind::Availability
        )
    }
}

impl Connection {
    pub(super) fn session(&self, call: &Call<'_>) -> Result<Session<'_>, bool> {
        match sdk::resolve_credential(&*self.credentials, call, &self.refresh) {
            Ok(keys) if keys.can_read() => Ok(Session {
                connection: self,
                credentials: vec![keys],
            }),
            Ok(_) => Err(false),
            Err(error) => Err(!sdk::is_reauthorization_required(error.as_ref())
                && !is_terminal_credential_error(error.as_ref())),
        }
    }
}

impl Session<'_> {
    pub fn safe_output(&self, value: &impl serde::Serialize) -> bool {
        serde_json::to_value(value).is_ok_and(|data| {
            !self
                .credentials
                .iter()
                .any(|keys| contains_secret(&data, keys))
        })
    }
    pub fn receipt(&self, call: &Call<'_>, response: &Exchange, object: &str) -> Receipt {
        let safe = |s: &str| {
            if self.credentials.iter().any(|keys| keys.contains_secret(s)) {
                String::new()
            } else {
                s.into()
            }
        };
        Receipt {
            call_id: call.id.clone(),
            idempotency_key: call.idempotency_key.clone(),
            provider: "google-docs".into(),
            provider_request_id: safe(&response.request_id),
            provider_object_id: safe(object),
            observed_at: Rfc3339NanoTimestamp::now_utc(),
            ..Default::default()
        }
    }
    pub fn send(
        &mut self,
        call: &Call<'_>,
        path: &str,
        payload: Option<&[u8]>,
    ) -> Result<Exchange, FailureKind> {
        for attempt in 0..2 {
            let keys = self.credentials.last().expect("session has credentials");
            let mut request = ProviderHttpRequest::new(
                if payload.is_some() { "POST" } else { "GET" },
                format!("{}{path}", self.connection.endpoint),
            )
            .header(
                "Authorization",
                format!("Bearer {}", keys.access_token.reveal()),
            );
            if let Some(bytes) = payload {
                request = request
                    .header("Content-Type", "application/json; charset=UTF-8")
                    .body(bytes);
            }
            let mut response = self
                .connection
                .http
                .send_traced(&request)
                .map_err(|_| FailureKind::Transport)?;
            let status = response.status();
            let headers = response.headers();
            let delay =
                parse_retry_after(headers.get("Retry-After").unwrap_or(""), SystemTime::now());
            let request_id = headers
                .get("X-Goog-Request-Id")
                .filter(|s| !s.is_empty())
                .or_else(|| headers.get("X-Request-Id"))
                .unwrap_or("")
                .to_owned();
            let limit = if (200..300).contains(&status) {
                self.connection.max_response_bytes
            } else {
                sdk::providerhttp::MAX_ERROR_BODY_BYTES
            };
            let body = match read_bounded_body(&mut response, limit) {
                Ok(bytes) => Some(bytes),
                Err(ProviderHttpError::BodyTooLarge(_)) => None,
                Err(_) => return Err(FailureKind::Transport),
            };
            if status == 401
                && attempt == 0
                && self
                    .connection
                    .credentials
                    .supports_refresh_after_rejection()
                && let Ok(fresh) = sdk::resolve_credential_after_rejection(
                    &*self.connection.credentials,
                    call,
                    &self.connection.refresh,
                )
                && fresh.can_read()
            {
                self.credentials.push(fresh);
                continue;
            }
            return Ok(Exchange {
                status,
                body,
                request_id,
                delay,
            });
        }
        unreachable!("refresh is attempted once per request")
    }
}
