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
        let url = format!("{}{path}", self.connection.endpoint);
        self.send_with_refresh(
            call,
            &url,
            payload.map(|bytes| ("application/json; charset=UTF-8", bytes)),
            None,
        )
    }

    pub fn read_drive(
        &mut self,
        call: &Call<'_>,
        path: &str,
        deadline: std::time::Instant,
    ) -> Result<Exchange, FailureKind> {
        let url = format!("{}{path}", self.connection.drive_endpoint);
        self.send_with_refresh(call, &url, None, Some(deadline))
    }

    pub fn create_drive_file(
        &self,
        upload: &drive::Upload,
        deadline: std::time::Instant,
    ) -> Result<Exchange, ProviderHttpError> {
        self.send_once(
            &format!("{}{}", self.connection.drive_endpoint, upload.path),
            Some((&upload.content_type, &upload.body)),
            Some(deadline),
        )
    }

    fn refresh_after_rejection(&mut self, call: &Call<'_>) -> Result<bool, bool> {
        if !self
            .connection
            .credentials
            .supports_refresh_after_rejection()
        {
            return Ok(false);
        }
        match sdk::resolve_credential_after_rejection(
            &*self.connection.credentials,
            call,
            &self.connection.refresh,
        ) {
            Ok(keys) if keys.can_read() => {
                self.credentials.push(keys);
                Ok(true)
            }
            Ok(_) => Ok(false),
            Err(error) => Err(!sdk::is_reauthorization_required(error.as_ref())
                && !is_terminal_credential_error(error.as_ref())),
        }
    }
    pub fn refresh_create_credential(&mut self, call: &Call<'_>) -> bool {
        self.refresh_after_rejection(call)
            .unwrap_or_else(|transient| transient)
    }
    fn send_with_refresh(
        &mut self,
        call: &Call<'_>,
        url: &str,
        payload: Option<(&str, &[u8])>,
        deadline: Option<std::time::Instant>,
    ) -> Result<Exchange, FailureKind> {
        let first = self
            .send_once(url, payload, deadline)
            .map_err(|_| FailureKind::Transport)?;
        if first.status == 401 && self.refresh_after_rejection(call).unwrap_or(false) {
            return self
                .send_once(url, payload, deadline)
                .map_err(|_| FailureKind::Transport);
        }
        Ok(first)
    }

    fn send_once(
        &self,
        url: &str,
        payload: Option<(&str, &[u8])>,
        deadline: Option<std::time::Instant>,
    ) -> Result<Exchange, ProviderHttpError> {
        let keys = self.credentials.last().expect("session has credentials");
        let mut request =
            ProviderHttpRequest::new(if payload.is_some() { "POST" } else { "GET" }, url).header(
                "Authorization",
                format!("Bearer {}", keys.access_token.reveal()),
            );
        if let Some((content_type, bytes)) = payload {
            request = request.header("Content-Type", content_type).body(bytes);
        }
        let mut response = match deadline {
            Some(limit) => self.connection.http.send_traced_before(&request, limit)?,
            None => self.connection.http.send_traced(&request)?,
        };
        let status = response.status();
        let headers = response.headers();
        let delay = parse_retry_after(headers.get("Retry-After").unwrap_or(""), SystemTime::now());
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
            Err(error) => return Err(error),
        };
        Ok(Exchange {
            status,
            body,
            request_id,
            delay,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use sdk::providerhttp::{ProviderHttpResponse, ProviderHttpTransport, ResponseHeaders};
    use sdk::{CallId, ConnectionRef, OperationRef, SecretString, StaticCredentialProvider};
    use std::{collections::HashMap, sync::Mutex, time::Instant};

    #[derive(Default)]
    struct DriveTransport(Mutex<Vec<(String, String)>>);
    impl ProviderHttpTransport for DriveTransport {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            self.0
                .lock()
                .unwrap()
                .push((request.method.clone(), request.url.clone()));
            Ok(ProviderHttpResponse::new(
                401,
                ResponseHeaders::new(vec![]),
                Box::new(std::io::empty()),
            ))
        }
    }
    #[test]
    fn drive_dispatch_respects_endpoint_and_expired_deadline() {
        let transport = Arc::new(DriveTransport::default());
        let connection = ConnectionRef::new("google", "docs");
        let client = DocsClient::with_http_client(
            Config {
                drive_endpoint: "https://drive.example.test".into(),
                ..Default::default()
            },
            Arc::new(StaticCredentialProvider::new(HashMap::from([(
                connection.clone(),
                Credentials {
                    access_token: SecretString::new("test-token"),
                    ..Default::default()
                },
            )]))),
            ProviderHttpClient::with_transport(transport.clone(), Duration::from_secs(25)).unwrap(),
        )
        .unwrap();
        let call = Call::new(
            CallId::new("61a2326b-dea4-5c92-987e-58e7d98bc451"),
            connection,
            OperationRef::new("google-docs", "createDocument"),
        )
        .unwrap();
        let upload = drive::Upload::encode(
            &CreateDocumentInput {
                title: "Sample".into(),
                ..Default::default()
            },
            "test-key",
        );
        let mut session = client.connection.session(&call).unwrap();
        let deadline = Instant::now() + Duration::from_secs(10);
        assert_eq!(
            session
                .read_drive(&call, "/drive/v3/files", deadline)
                .unwrap()
                .status,
            401
        );
        assert!(
            matches!(session.create_drive_file(&upload,Instant::now()),Err(error) if error.is_provably_not_sent())
        );
        assert_eq!(
            session.create_drive_file(&upload, deadline).unwrap().status,
            401
        );
        assert_eq!(
            *transport.0.lock().unwrap(),
            vec![
                (
                    "GET".into(),
                    "https://drive.example.test/drive/v3/files".into()
                ),
                (
                    "POST".into(),
                    format!("https://drive.example.test{}", upload.path)
                )
            ]
        );
    }
}
