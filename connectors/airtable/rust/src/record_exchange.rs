// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, GetRecordInput};
use dex_connectors_sdk::{
    Call, FailureKind, Receipt, projectconfig::ProjectConfigError, providerhttp,
};
use std::{
    fmt::Write,
    time::{Duration, Instant, SystemTime},
};

pub(crate) struct TableRequestBody {
    pub(crate) bytes: Option<Vec<u8>>,
    pub(crate) write_deadline: Option<Instant>,
}

pub(crate) struct RecordExchangeFailure {
    pub(crate) branch: &'static str,
    pub(crate) kind: FailureKind,
    pub(crate) message: &'static str,
    pub(crate) receipt: Receipt,
    pub(crate) delay: f64,
    pub(crate) can_resend: bool,
    pub(crate) is_http_failure: bool,
    pub(crate) has_definite_refusal: bool,
}
impl RecordExchangeFailure {
    fn invalid_input(message: &'static str) -> Self {
        Self {
            branch: "defect",
            kind: FailureKind::Validation,
            message,
            receipt: Receipt::default(),
            delay: 0.0,
            can_resend: false,
            is_http_failure: false,
            has_definite_refusal: false,
        }
    }
    pub(crate) fn should_retry_write(&self, call: &Call<'_>) -> bool {
        let repeated = call.attempt().unwrap_or(1) > 1;
        self.branch.is_empty()
            || self.branch == "invalidResponse"
            || (self.is_http_failure && (!self.has_definite_refusal || repeated))
            || (repeated && self.branch == "defect" && self.kind == FailureKind::Authentication)
    }
}
impl Client {
    pub(crate) fn exchange_record(
        &self,
        call: &Call<'_>,
        method: &str,
        input: &GetRecordInput,
    ) -> Result<Vec<u8>, Box<RecordExchangeFailure>> {
        if !valid_id(&input.base_id, "app")
            || !valid_id(&input.record_id, "rec")
            || !valid_identifier(&input.table_id_or_name)
        {
            return Err(Box::new(RecordExchangeFailure::invalid_input(
                "Invalid Airtable base, table, or record identifier",
            )));
        }
        let path = format!(
            "/v0/{}/{}/{}",
            input.base_id,
            escape_segment(&input.table_id_or_name),
            input.record_id
        );
        self.exchange_table(call, method, &input.base_id, path, &input.record_id, None)
    }
    pub(crate) fn exchange_table(
        &self,
        call: &Call<'_>,
        method: &str,
        base_id: &str,
        path: String,
        object_id: &str,
        request_body: Option<Vec<u8>>,
    ) -> Result<Vec<u8>, Box<RecordExchangeFailure>> {
        self.exchange_before(
            call,
            method,
            base_id,
            path,
            object_id,
            TableRequestBody {
                bytes: request_body,
                write_deadline: None,
            },
        )
    }
    pub(crate) fn exchange_before(
        &self,
        call: &Call<'_>,
        method: &str,
        base_id: &str,
        path: String,
        object_id: &str,
        payload: TableRequestBody,
    ) -> Result<Vec<u8>, Box<RecordExchangeFailure>> {
        let branch = |branch, kind, message, receipt| {
            Err(Box::new(RecordExchangeFailure {
                branch,
                kind,
                message,
                receipt,
                delay: 0.0,
                can_resend: false,
                is_http_failure: false,
                has_definite_refusal: false,
            }))
        };
        let retry = |kind, delay, can_resend| {
            Err(Box::new(RecordExchangeFailure {
                branch: "",
                kind,
                message: "Airtable record request could not complete",
                receipt: Receipt::default(),
                delay,
                can_resend,
                is_http_failure: false,
                has_definite_refusal: false,
            }))
        };
        if let Err(delay) = self.reserve_request(base_id) {
            return retry(FailureKind::RateLimit, delay.as_secs_f64(), true);
        }
        let credentials = match self.credentials.resolve(call) {
            Ok(value) => value,
            Err(error) if dex_connectors_sdk::is_reauthorization_required(error.as_ref()) => {
                return branch(
                    "providerRejected",
                    FailureKind::Authentication,
                    "Airtable connection requires authorization",
                    Receipt::default(),
                );
            }
            Err(error)
                if matches!(
                    error.downcast_ref::<ProjectConfigError>(),
                    Some(
                        ProjectConfigError::ObjectNotFound
                            | ProjectConfigError::ConnectionNotSelected
                            | ProjectConfigError::BrokerRejected(_)
                    )
                ) =>
            {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Airtable credentials are unavailable",
                    Receipt::default(),
                );
            }
            Err(_) => return retry(FailureKind::Availability, 0.0, true),
        };
        let token = credentials.personal_access_token.reveal();
        if token.is_empty() || !providerhttp::is_header_safe_credential(token) {
            return branch(
                "defect",
                FailureKind::Authentication,
                "Invalid Airtable personal access token",
                Receipt::default(),
            );
        }
        let request =
            providerhttp::ProviderHttpRequest::new(method, format!("{}{}", self.endpoint, path))
                .header("Authorization", format!("Bearer {token}"))
                .header("Accept", "application/json");
        let request = match payload.bytes {
            Some(body) => request
                .header("Content-Type", "application/json")
                .body(body),
            None => request,
        };
        let response = match payload.write_deadline {
            Some(deadline) => self.http.send_traced_before(&request, deadline),
            None => self.http.send_traced(&request),
        };
        let mut response = match response {
            Ok(response) => response,
            Err(error) => return retry(FailureKind::Transport, 0.0, error.is_provably_not_sent()),
        };
        let receipt = Receipt {
            provider_object_id: object_id.to_owned(),
            ..Receipt::default()
        };
        let body = match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return branch(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Airtable response exceeds configured size",
                    receipt,
                );
            }
            Err(_) => return retry(FailureKind::Transport, 0.0, false),
        };
        if call.operation.operation_id == "recordChanged"
            && (200..300).contains(&response.status())
            && contains_credential(&body, token)
        {
            return branch(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Airtable poll response",
                receipt,
            );
        }
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let status = response.status();
        let provider_code = if body.len() <= 64 * 1024 {
            providerhttp::read_error_tokens(&body, &["/error/type", "/error"])
                .into_iter()
                .find(|token| {
                    let bytes = token.as_bytes();
                    (2..=64).contains(&bytes.len())
                        && bytes[0].is_ascii_uppercase()
                        && bytes
                            .iter()
                            .all(|b| b.is_ascii_uppercase() || b.is_ascii_digit() || *b == b'_')
                })
        } else {
            None
        };
        let has_definite_refusal =
            matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
                && provider_code.is_some();
        let kind = match status {
            200..=299 => return Ok(body),
            429 => {
                self.hold_after_rate_limit(base_id);
                return retry(FailureKind::RateLimit, delay.max(30.0), true);
            }
            408 | 500 | 502.. => return retry(FailureKind::Availability, delay, status == 503),
            404 => FailureKind::NotFound,
            401 => FailureKind::Authentication,
            403 => FailureKind::Authorization,
            422 if provider_code.as_deref() == Some("LIST_RECORDS_ITERATOR_NOT_AVAILABLE") => {
                FailureKind::NotFound
            }
            400 | 413 | 422 => FailureKind::Validation,
            300..=399 => FailureKind::Protocol,
            _ => FailureKind::ProviderRejection,
        };
        Err(Box::new(RecordExchangeFailure {
            branch: if status == 404 {
                "notFound"
            } else {
                "providerRejected"
            },
            kind,
            message: "Airtable rejected the record request",
            receipt,
            delay: 0.0,
            can_resend: false,
            is_http_failure: true,
            has_definite_refusal,
        }))
    }

    fn reserve_request(&self, base_id: &str) -> Result<(), Duration> {
        let delay = {
            let mut slots = self.next_request.lock().expect("Airtable request pacing");
            let now = Instant::now();
            if slots.len() >= 256 {
                slots.retain(|_, slot| *slot > now);
            }
            let slot = slots.entry(base_id.to_owned()).or_insert(now);
            let delay = slot.saturating_duration_since(now);
            if delay > Duration::from_secs(2) {
                return Err(delay);
            }
            *slot = now + delay + Duration::from_millis(200);
            delay
        };
        if !delay.is_zero() {
            std::thread::sleep(delay);
        }
        Ok(())
    }
    fn hold_after_rate_limit(&self, base_id: &str) {
        let until = Instant::now() + Duration::from_secs(30);
        self.next_request
            .lock()
            .expect("Airtable request pacing")
            .entry(base_id.to_owned())
            .and_modify(|slot| *slot = (*slot).max(until))
            .or_insert(until);
    }
}
pub(crate) fn valid_identifier(value: &str) -> bool {
    !value.is_empty() && value.len() <= 1000 && !value.chars().any(char::is_control)
}
pub(crate) fn valid_id(value: &str, prefix: &str) -> bool {
    value.strip_prefix(prefix).is_some_and(|suffix| {
        suffix.len() == 14 && suffix.bytes().all(|byte| byte.is_ascii_alphanumeric())
    })
}
pub(crate) fn escape_segment(value: &str) -> String {
    let mut escaped = String::new();
    for byte in value.bytes() {
        if byte.is_ascii_alphanumeric() || b"-_.~$&+:=@".contains(&byte) {
            escaped.push(byte as char);
        } else {
            write!(escaped, "%{byte:02X}").expect("write to string");
        }
    }
    escaped
}

fn contains_credential(body: &[u8], token: &str) -> bool {
    // Inspect only string literals so arbitrary-precision cell numbers stay opaque.
    let mut bytes = body.iter().copied().enumerate();
    while let Some((start, byte)) = bytes.next() {
        if byte != b'"' {
            continue;
        }
        loop {
            match bytes.next() {
                Some((_, b'\\')) => {
                    bytes.next();
                }
                Some((end, b'"')) => {
                    match serde_json::from_slice::<std::borrow::Cow<'_, str>>(&body[start..=end]) {
                        Ok(text) if !text.contains(token) => break,
                        _ => return true,
                    }
                }
                Some(_) => {}
                None => return true,
            }
        }
    }
    false
}
#[cfg(test)]
mod poll_response_tests {
    use super::contains_credential;
    #[test]
    fn detects_escaped_secrets_in_keys_and_values_without_parsing_cell_numbers() {
        assert!(contains_credential(
            br#"{"items":[{"test\u002dtoken":42}]}"#,
            "test-token"
        ));
        assert!(contains_credential(
            br#"{"items":["test\u002dtoken"]}"#,
            "test-token"
        ));
        assert!(!contains_credential(
            br#"{"amount":1e400,"note":"a \"quoted\" field"}"#,
            "test-token"
        ));
    }
}
