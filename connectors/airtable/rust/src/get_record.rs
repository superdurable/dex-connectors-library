// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, Rfc3339NanoTimestamp, ValidationError, projectconfig::ProjectConfigError,
    providerhttp,
};
use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use std::{
    collections::BTreeMap,
    fmt::Write,
    sync::Arc,
    time::{Duration, Instant, SystemTime},
};

/// Identifies one Airtable record in a base and table.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetRecordInput {
    /// Stable base ID beginning with app.
    pub base_id: String,
    /// Table ID or literal table name.
    pub table_id_or_name: String,
    /// Stable record ID beginning with rec.
    pub record_id: String,
}

/// An Airtable record with its UTC creation time and exact JSON cell values.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Record {
    /// Stable provider record ID.
    pub id: String,
    /// Instant the record was created, in UTC with nanosecond precision.
    pub created_time: Rfc3339NanoTimestamp,
    /// Fields keyed by provider names or IDs. JSON numbers retain their wire precision.
    pub fields: BTreeMap<String, Box<RawValue>>,
}

/// Query one record. Airtable may find a record elsewhere in the same base.
pub struct GetRecordOperation(pub(crate) Arc<Client>);
impl Query for GetRecordOperation {
    type Input = GetRecordInput;
    type Output = Record;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetRecord::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &GetRecordInput) -> QueryAttempt<Record> {
        let failure = |kind, message| Failure::new(kind, "airtable", "getRecord", message);
        let branch = |branch, kind, message, receipt| {
            QueryAttempt::branch(
                branch,
                Record::default(),
                receipt,
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, delay| {
            QueryAttempt::retry(
                failure(kind, "Airtable record request could not complete"),
                delay,
            )
        };
        if !valid_id(&input.base_id, "app")
            || !valid_id(&input.record_id, "rec")
            || input.table_id_or_name.is_empty()
            || input.table_id_or_name.len() > 1000
            || input.table_id_or_name.chars().any(char::is_control)
        {
            return branch(
                "defect",
                FailureKind::Validation,
                "Invalid Airtable base, table, or record identifier",
                Receipt::default(),
            );
        }
        if let Err(delay) = self.0.reserve_request(&input.base_id) {
            return retry(FailureKind::RateLimit, delay.as_secs_f64());
        }
        let credentials = match self.0.credentials.resolve(call) {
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
            Err(_) => return retry(FailureKind::Availability, 0.0),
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
        let url = format!(
            "{}/v0/{}/{}/{}",
            self.0.endpoint,
            input.base_id,
            escape_segment(&input.table_id_or_name),
            input.record_id
        );
        let request = providerhttp::ProviderHttpRequest::new("GET", url)
            .header("Authorization", format!("Bearer {token}"))
            .header("Accept", "application/json");
        let Ok(mut response) = self.0.http.send_traced(&request) else {
            return retry(FailureKind::Transport, 0.0);
        };
        let receipt = Receipt {
            provider_object_id: input.record_id.clone(),
            ..Receipt::default()
        };
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return branch(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Airtable response exceeds configured size",
                    receipt,
                );
            }
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let kind = match response.status() {
            200..=299 => {
                return match decode_record(&body, &input.record_id) {
                    Some(record) => QueryAttempt::branch("found", record, receipt, None),
                    None => branch(
                        "invalidResponse",
                        FailureKind::Protocol,
                        "Invalid Airtable record response",
                        receipt,
                    ),
                };
            }
            429 => {
                self.0.hold_after_rate_limit(&input.base_id);
                return retry(FailureKind::RateLimit, delay.max(30.0));
            }
            408 | 500 | 502.. => return retry(FailureKind::Availability, delay),
            404 => {
                return branch(
                    "notFound",
                    FailureKind::NotFound,
                    "Airtable did not find the record",
                    receipt,
                );
            }
            401 => FailureKind::Authentication,
            403 => FailureKind::Authorization,
            422 if body.len() <= 64 * 1024
                && providerhttp::read_error_tokens(&body, &["/error/type", "/error"])
                    .iter()
                    .any(|token| token == "LIST_RECORDS_ITERATOR_NOT_AVAILABLE") =>
            {
                FailureKind::NotFound
            }
            400 | 413 | 422 => FailureKind::Validation,
            300..=399 => FailureKind::Protocol,
            _ => FailureKind::ProviderRejection,
        };
        branch(
            "providerRejected",
            kind,
            "Airtable rejected the record request",
            receipt,
        )
    }
}
/// Bind the getRecord Query and its typed branch targets to a Dex Step.
pub fn new_get_record_step<I>(
    config: QueryStepConfig<I, GetRecordOperation>,
) -> Result<QueryStep<I, GetRecordOperation>, ValidationError> {
    if config.connection.provider != "airtable" {
        return Err(ValidationError::new("Airtable provider differs"));
    }
    QueryStep::new(config)
}
impl Client {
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
fn valid_id(value: &str, prefix: &str) -> bool {
    value.strip_prefix(prefix).is_some_and(|suffix| {
        suffix.len() == 14 && suffix.bytes().all(|byte| byte.is_ascii_alphanumeric())
    })
}
fn escape_segment(value: &str) -> String {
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
fn decode_record(body: &[u8], expected_id: &str) -> Option<Record> {
    let wire: ProviderFields = serde_json::from_slice(body).ok()?;
    let id: String = wire.value("id")?;
    if id != expected_id {
        return None;
    }
    let timestamp: Rfc3339NanoTimestamp = wire.value("createdtime")?;
    let fields = match wire.0.get("fields") {
        None => BTreeMap::new(),
        Some(raw) => serde_json::from_str::<Option<BTreeMap<String, Box<RawValue>>>>(raw.get())
            .ok()?
            .unwrap_or_default(),
    };
    Some(Record {
        id,
        created_time: timestamp.to_utc(),
        fields,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn preserves_literal_table_names_and_nanosecond_records() {
        assert_eq!(escape_segment("Case / 人+?"), "Case%20%2F%20%E4%BA%BA+%3F");
        let wire=br#"{"ID":"recPolicyStandard","createdTIME":"2026-11-01T12:15:12.123456789+05:30","fields":{"Amount":1.0000000000000000001}}"#;
        let record = decode_record(wire, "recPolicyStandard").unwrap();
        assert_eq!(
            record.created_time.as_wire_str(),
            "2026-11-01T06:45:12.123456789Z"
        );
        assert_eq!(record.fields["Amount"].get(), "1.0000000000000000001");
        assert!(decode_record(wire, "recOtherRecord123").is_none());
    }
}
