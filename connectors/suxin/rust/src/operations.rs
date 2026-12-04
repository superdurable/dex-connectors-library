// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Query the provider for the organization list.
pub struct ListOrganizationsOperation {
    client: Arc<Client>,
}
impl ListOrganizationsOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self { client }
    }

    fn fetch(
        &self,
        request: providerhttp::ProviderHttpRequest,
    ) -> Result<Vec<u8>, Box<QueryAttempt<ListOrganizationsOutput>>> {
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
                401 | 403 => FailureKind::Authentication,
                _ => FailureKind::ProviderRejection,
            };
            return Err(Box::new(failed(
                "providerRejected",
                kind,
                "Suxin rejected the request",
            )));
        }
        Ok(body)
    }
}
impl Query for ListOrganizationsOperation {
    type Input = ListOrganizationsInput;
    type Output = ListOrganizationsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListOrganizations::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_credential(credentials.app_id.reveal())
                    && valid_credential(credentials.api_key.reveal()) =>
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
        let authorization = serde_json::json!({"appId": credentials.app_id.reveal(),"apiKey": credentials.api_key.reveal()});
        let token_request = providerhttp::ProviderHttpRequest::new(
            "POST",
            "https://pc.suxin365.com/api/v1/auth/token",
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .body(authorization.to_string().into_bytes());
        let body = match self.fetch(token_request) {
            Ok(body) => body,
            Err(outcome) => return *outcome,
        };
        let (token, user_id) = match authorization_data(&body) {
            Ok(data) => data,
            Err(outcome) => return *outcome,
        };
        let endpoint = format!("https://pc.suxin365.com/api/v1/org/list?userId={user_id}");
        let request = providerhttp::ProviderHttpRequest::new("GET", endpoint)
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {token}"));
        match self.fetch(request) {
            Ok(body) => organizations(&body).unwrap_or_else(|outcome| *outcome),
            Err(outcome) => *outcome,
        }
    }
}
fn valid_credential(text: &str) -> bool {
    !text.is_empty() && text.len() <= 2048 && text.bytes().all(|b| (33..127).contains(&b))
}
fn valid_id(text: &str) -> bool {
    !text.is_empty() && text.len() <= 256 && text.bytes().all(|b| b.is_ascii_digit())
}
fn field<T: serde::de::DeserializeOwned>(
    object: &ProviderFields,
    name: &str,
) -> Result<Option<T>, serde_json::Error> {
    match object.0.get(name) {
        None => Ok(None),
        Some(raw) => serde_json::from_str(raw.get()),
    }
}
type ResponseDecision = Box<QueryAttempt<ListOrganizationsOutput>>;
fn envelope(body: &[u8]) -> Result<ProviderFields, ResponseDecision> {
    serde_json::from_str(&String::from_utf8_lossy(body)).map_err(|_| invalid())
}
fn success(envelope: &ProviderFields) -> Result<(), ResponseDecision> {
    match field(envelope, "success").map_err(|_| invalid())? {
        Some(true) => Ok(()),
        Some(false) => {
            let code = envelope
                .0
                .get("code")
                .map(|raw| raw.get().trim_matches('"'))
                .unwrap_or("");
            Err(Box::new(match code {
                "5000" => retry(
                    FailureKind::Availability,
                    "Suxin temporarily unavailable",
                    0.0,
                ),
                "4010" => failed(
                    "providerRejected",
                    FailureKind::Authentication,
                    "Suxin rejected the request",
                ),
                _ => failed(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "Suxin rejected the request",
                ),
            }))
        }
        None => Err(invalid()),
    }
}
fn authorization_data(body: &[u8]) -> Result<(String, String), ResponseDecision> {
    let reply = envelope(body)?;
    let data: ProviderFields = field(&reply, "data")
        .map_err(|_| invalid())?
        .unwrap_or_default();
    let token: String = field(&data, "accesstoken")
        .map_err(|_| invalid())?
        .unwrap_or_default();
    let user_id: String = field(&data, "userid")
        .map_err(|_| invalid())?
        .unwrap_or_default();
    success(&reply)?;
    if valid_credential(&token) && valid_id(&user_id) {
        Ok((token, user_id))
    } else {
        Err(invalid())
    }
}
fn organizations(body: &[u8]) -> Result<QueryAttempt<ListOrganizationsOutput>, ResponseDecision> {
    let reply = envelope(body)?;
    let rows: Option<Vec<Option<ProviderFields>>> = field(&reply, "data").map_err(|_| invalid())?;
    let summaries = rows
        .map(|items| {
            items
                .into_iter()
                .map(|row| {
                    let row = row.unwrap_or_default();
                    Ok(OrganizationSummary {
                        id: field(&row, "orgid")?.unwrap_or_default(),
                        name: field(&row, "name")?.unwrap_or_default(),
                        entity_type: field(&row, "entitytype")?.unwrap_or_default(),
                        certify_status: field(&row, "certifystatus")?.unwrap_or_default(),
                    })
                })
                .collect::<Result<Vec<_>, serde_json::Error>>()
        })
        .transpose()
        .map_err(|_| invalid())?;
    success(&reply)?;
    let organizations = summaries.ok_or_else(invalid)?;
    for org in &organizations {
        if !valid_id(&org.id)
            || org.name.is_empty()
            || org.name.len() > 512
            || !matches!(org.entity_type.as_str(), "COMPANY" | "SELF_EMPLOYED")
            || !matches!(org.certify_status.as_str(), "VERIFIED" | "UNVERIFIED")
        {
            return Err(invalid());
        }
    }
    Ok(QueryAttempt::branch(
        "listed",
        ListOrganizationsOutput { organizations },
        Receipt::default(),
        None,
    ))
}
fn invalid() -> ResponseDecision {
    Box::new(failed(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Suxin response",
    ))
}
/// Bind the organization list query to its manifest retry defaults and application branches.
pub fn new_list_organizations_step<I>(
    config: QueryStepConfig<I, ListOrganizationsOperation>,
) -> Result<QueryStep<I, ListOrganizationsOperation>, ValidationError> {
    if config.connection.provider != "suxin" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListOrganizationsOutput> {
    QueryAttempt::branch(
        branch,
        ListOrganizationsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "suxin", "listOrganizations", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListOrganizationsOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "suxin", "listOrganizations", message),
        delay,
    )
}
