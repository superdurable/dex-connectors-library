// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, credentials, fields::Fields, generated_definitions};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use serde::{Deserialize, Serialize};
use std::{sync::Arc, time::SystemTime};

/// One WhatsApp Business Account and an optional continuation cursor.
#[derive(Default, Clone, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListPhoneNumbersInput {
    /// Numeric WhatsApp Business Account ID from Meta Business Settings.
    pub business_account_id: String,
    /// Opaque cursor returned by a preceding page. Empty starts a new listing.
    pub after: String,
}
/// A phone number visible to the selected Meta system user.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct BusinessPhoneNumber {
    /// Numeric phone-number ID used for messaging.
    pub id: String,
    /// Business display name verified by Meta.
    pub verified_name: String,
    /// Provider-formatted business telephone number.
    pub display_phone_number: String,
}
/// One bounded page of registered business phone numbers.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct PhoneNumbersPage {
    /// At most 100 entries in provider order.
    pub numbers: Vec<BusinessPhoneNumber>,
    /// Cursor for a subsequent page, empty if absent.
    pub next_cursor: String,
}
/// Read one page without following provider-supplied paging URLs.
pub struct ListPhoneNumbersOperation(pub(crate) Arc<Client>);
impl Query for ListPhoneNumbersOperation {
    type Input = ListPhoneNumbersInput;
    type Output = PhoneNumbersPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListPhoneNumbers::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure =
            |kind, message| Failure::new(kind, "whatsapp-business", "listPhoneNumbers", message);
        let branch = |name, kind, message| {
            QueryAttempt::branch(
                name,
                PhoneNumbersPage::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, message, delay| QueryAttempt::retry(failure(kind, message), delay);
        if !numeric_id(&input.business_account_id)
            || input.after.len() > 4096
            || input.after.contains(['\r', '\n', '\0'])
        {
            return branch(
                "defect",
                FailureKind::Validation,
                "Invalid WhatsApp account or cursor",
            );
        }
        let token = match self.0.credentials.resolve(call) {
            Ok(material)
                if providerhttp::is_header_safe_credential(material.access_token.reveal()) =>
            {
                material.access_token
            }
            Err(error) if !credentials::terminal(&error) => {
                return retry(
                    FailureKind::Availability,
                    "Meta credentials temporarily unavailable",
                    0.0,
                );
            }
            _ => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Meta connection credentials",
                );
            }
        };
        let mut url = format!(
            "{}/{}/phone_numbers",
            self.0.endpoint, input.business_account_id
        );
        if !input.after.is_empty() {
            url.push('?');
            url.push_str(
                &form_urlencoded::Serializer::new(String::new())
                    .append_pair("after", &input.after)
                    .finish()
                    .replace('*', "%2A")
                    .replace("%7E", "~"),
            );
        }
        let request = ProviderHttpRequest::new("GET", url)
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {}", token.reveal()))
            .header("User-Agent", "Dex Connector (https://superdurable.io)");
        let Ok(mut response) = self.0.http.send_traced(&request) else {
            return retry(FailureKind::Transport, "Meta request failed", 0.0);
        };
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let status = response.status();
        let body = providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes);
        if body.as_ref().is_ok_and(|b| {
            b.windows(token.reveal().len())
                .any(|window| window == token.reveal().as_bytes())
        }) {
            return branch(
                "defect",
                FailureKind::Authentication,
                "Meta response contains connection credentials",
            );
        }
        if status == 429 {
            return retry(
                FailureKind::RateLimit,
                "Meta rate limited the request",
                delay,
            );
        }
        if status == 408 || status >= 500 {
            return retry(
                FailureKind::Availability,
                "Meta temporarily unavailable",
                delay,
            );
        }
        if status >= 400
            && let Ok(bytes) = &body
            && let Some(kind) = graph_retry(bytes)
        {
            return retry(kind, "Meta deferred the request", delay);
        }
        if matches!(body, Err(ProviderHttpError::BodyTooLarge(_))) {
            return branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "Meta response exceeded the configured limit",
            );
        }
        if status == 404 {
            return branch(
                "notFound",
                FailureKind::NotFound,
                "WhatsApp Business Account not found",
            );
        }
        if status != 200 {
            return branch(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Meta rejected the request",
            );
        }
        let Ok(bytes) = body else {
            return retry(FailureKind::Transport, "Meta response interrupted", 0.0);
        };
        match decode_page(&bytes) {
            Some(page)
                if page.next_cursor.contains(token.reveal())
                    || page.numbers.iter().any(|n| {
                        [&n.id, &n.verified_name, &n.display_phone_number]
                            .iter()
                            .any(|s| s.contains(token.reveal()))
                    }) =>
            {
                branch(
                    "defect",
                    FailureKind::Authentication,
                    "Meta response contains connection credentials",
                )
            }
            Some(page) => QueryAttempt::branch("listed", page, Receipt::default(), None),
            None => branch(
                "invalidResponse",
                FailureKind::Protocol,
                "Meta returned invalid phone-number JSON",
            ),
        }
    }
}
pub(super) fn numeric_id(id: &str) -> bool {
    (1..=40).contains(&id.len()) && id.bytes().all(|b| b.is_ascii_digit())
}

pub(super) fn graph_retry(bytes: &[u8]) -> Option<FailureKind> {
    let fields: Fields = serde_json::from_str(&String::from_utf8_lossy(bytes)).ok()?;
    let (mut code, mut transient) = (0_i64, false);
    for (key, raw) in fields.0 {
        if !key.eq_ignore_ascii_case("error") {
            continue;
        }
        if raw.get() == "null" {
            code = 0;
            transient = false;
            continue;
        }
        let error: Fields = serde_json::from_str(raw.get()).ok()?;
        for (key, raw) in error.0 {
            if raw.get() == "null" {
                continue;
            }
            if key.eq_ignore_ascii_case("code") {
                code = serde_json::from_str(raw.get()).ok()?;
            }
            if key.eq_ignore_ascii_case("is_transient") {
                transient = serde_json::from_str(raw.get()).ok()?;
            }
        }
    }
    if matches!(
        code,
        4 | 17 | 32 | 341 | 613 | 130429 | 131056 | 80000..=80014
    ) {
        Some(FailureKind::RateLimit)
    } else {
        transient.then_some(FailureKind::Availability)
    }
}

fn decode_page(bytes: &[u8]) -> Option<PhoneNumbersPage> {
    let fields: Fields = serde_json::from_str(&String::from_utf8_lossy(bytes)).ok()?;
    let mut numbers = None;
    let mut next_cursor = String::new();
    for (key, raw) in fields.0 {
        if key.eq_ignore_ascii_case("data") {
            if raw.get() == "null" {
                numbers = None;
                continue;
            }
            let rows: Vec<Fields> = serde_json::from_str(raw.get()).ok()?;
            if rows.len() > 100 {
                return None;
            }
            let mut parsed = Vec::new();
            for row in rows {
                let mut phone = BusinessPhoneNumber::default();
                for (key, raw) in row.0 {
                    if raw.get() == "null" {
                        continue;
                    }
                    let target = match key.to_ascii_lowercase().as_str() {
                        "id" => &mut phone.id,
                        "verified_name" => &mut phone.verified_name,
                        "display_phone_number" => &mut phone.display_phone_number,
                        _ => continue,
                    };
                    *target = serde_json::from_str(raw.get()).ok()?;
                }
                parsed.push(phone);
            }
            numbers = Some(parsed);
        } else if key.eq_ignore_ascii_case("paging") && raw.get() != "null" {
            let paging: Fields = serde_json::from_str(raw.get()).ok()?;
            for (key, value) in paging.0 {
                if !key.eq_ignore_ascii_case("cursors") || value.get() == "null" {
                    continue;
                }
                let cursors: Fields = serde_json::from_str(value.get()).ok()?;
                for (key, value) in cursors.0 {
                    if key.eq_ignore_ascii_case("after") && value.get() != "null" {
                        next_cursor = serde_json::from_str(value.get()).ok()?;
                    }
                }
            }
        }
    }
    let numbers = numbers?;
    if next_cursor.len() > 4096
        || numbers.iter().any(|n| {
            !numeric_id(&n.id) || n.verified_name.is_empty() || n.display_phone_number.is_empty()
        })
    {
        return None;
    }
    Some(PhoneNumbersPage {
        numbers,
        next_cursor,
    })
}
/// Construct the phone-number Query Step with application-supplied branch targets.
pub fn new_list_phone_numbers_step<I>(
    config: QueryStepConfig<I, ListPhoneNumbersOperation>,
) -> Result<QueryStep<I, ListPhoneNumbersOperation>, ValidationError> {
    if config.connection.provider != "whatsapp-business" {
        return Err(ValidationError::new("WhatsApp Business provider differs"));
    }
    QueryStep::new(config)
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn checks_page_size_required_fields_and_cursor_bytes() {
        let row = json!({"id":"123","verified_name":"Example","display_phone_number":"+1","discard":"unused"});
        let read = |count, cursor: &str| {
            decode_page(&serde_json::to_vec(&json!({"data":vec![&row;count],"paging":{"next":"unused","cursors":{"after":cursor}}})).unwrap())
        };
        let boundary = read(100, &"é".repeat(2048)).unwrap();
        assert_eq!(boundary.numbers.len(), 100);
        assert_eq!(boundary.next_cursor.len(), 4096);
        assert!(read(101, "").is_none());
        assert!(read(0, &"é".repeat(2049)).is_none());
        assert!(decode_page(br#"{"DATA":[]}"#).unwrap().numbers.is_empty());
        for body in [
            br#"{"data":null}"#.as_slice(),
            br#"{"data":[{"id":"123"}]}"#,
            br#"{"data":7,"DATA":[]}"#,
        ] {
            assert!(decode_page(body).is_none());
        }
    }

    #[test]
    fn classifies_graph_throttles_before_transient_errors() {
        for code in [4, 17, 32, 341, 613, 80000, 80014, 130429, 131056] {
            let body = json!({"error":{"code":code,"is_transient":true}});
            assert_eq!(
                graph_retry(&serde_json::to_vec(&body).unwrap()),
                Some(FailureKind::RateLimit)
            );
        }
        assert_eq!(
            graph_retry(br#"{"error":{"code":80015,"is_transient":true}}"#),
            Some(FailureKind::Availability)
        );
        assert_eq!(
            graph_retry(br#"{"error":{"code":"4","is_transient":true}}"#),
            None
        );
    }
}
