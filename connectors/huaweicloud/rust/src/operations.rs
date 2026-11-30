// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

struct IamResponse {
    body: Vec<u8>,
    token: String,
}

/// Query the provider for the accessible IAM projects.
pub struct ListAccessibleProjectsOperation {
    client: Arc<Client>,
}
impl ListAccessibleProjectsOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self { client }
    }

    fn fetch(
        &self,
        request: providerhttp::ProviderHttpRequest,
        expected_status: u16,
    ) -> Result<IamResponse, Box<QueryAttempt<ListAccessibleProjectsOutput>>> {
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
        if response.status() != expected_status {
            let kind = match response.status() {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            return Err(Box::new(failed(
                "providerRejected",
                kind,
                "HuaweiCloud rejected the request",
            )));
        }
        Ok(IamResponse {
            body,
            token: response
                .headers()
                .get("X-Subject-Token")
                .unwrap_or("")
                .to_owned(),
        })
    }
}
impl Query for ListAccessibleProjectsOperation {
    type Input = ListAccessibleProjectsInput;
    type Output = ListAccessibleProjectsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListAccessibleProjects::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_credential(credentials.account_name.reveal())
                    && valid_credential(credentials.iam_username.reveal())
                    && valid_credential(credentials.iam_password.reveal()) =>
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
        let domain = serde_json::json!({"name": credentials.account_name.reveal()});
        let authorization = serde_json::json!({"auth": {
             "identity": {"methods":["password"],"password":{"user":{
                 "name": credentials.iam_username.reveal(),
                 "password": credentials.iam_password.reveal(),
                 "domain": domain}}},
             "scope":{"domain":domain}
        }});
        let login =
            iam_request("POST", "/v3/auth/tokens").body(authorization.to_string().into_bytes());
        let token = match self.fetch(login, 201) {
            Ok(reply) => reply.token,
            Err(attempt) => return *attempt,
        };
        if token.is_empty()
            || token.len() >= 32768
            || !token.bytes().all(|c| (33..127).contains(&c))
        {
            return invalid();
        }
        let request = iam_request("GET", "/v3/auth/projects").header("X-Auth-Token", token);
        match self.fetch(request, 200) {
            Ok(reply) => match decode_projects(&reply.body) {
                Some(projects) => QueryAttempt::branch(
                    "found",
                    ListAccessibleProjectsOutput { projects },
                    Receipt::default(),
                    None,
                ),
                None => invalid(),
            },
            Err(attempt) => *attempt,
        }
    }
}
fn iam_request(method: &str, path: &str) -> providerhttp::ProviderHttpRequest {
    providerhttp::ProviderHttpRequest::new(method, format!("https://iam.myhuaweicloud.com{path}"))
        .header("Accept", "application/json")
        .header("Content-Type", "application/json;charset=utf8")
}
fn valid_credential(text: &str) -> bool {
    !text.is_empty()
        && text.len() <= 512
        && text.trim() == text
        && !text.bytes().any(|byte| byte < 32 || byte == 127)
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
fn decode_projects(body: &[u8]) -> Option<Vec<AccessibleProject>> {
    let fields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let rows: Vec<ProviderFields> = field(&fields, "projects").ok()??;
    rows.into_iter()
        .map(|row| {
            let id: String = field(&row, "id").ok()??;
            let domain_id: String = field(&row, "domain_id").ok()??;
            let enabled = field(&row, "enabled").ok()??;
            let name = field(&row, "name").ok()?.unwrap_or_default();
            (!id.is_empty() && !domain_id.is_empty()).then_some(AccessibleProject {
                id,
                name,
                enabled,
                domain_id,
            })
        })
        .collect()
}
fn invalid() -> QueryAttempt<ListAccessibleProjectsOutput> {
    failed(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid IAM response",
    )
}
/// Bind the accessible IAM projects query to its manifest retry defaults and application branches.
pub fn new_list_accessible_projects_step<I>(
    config: QueryStepConfig<I, ListAccessibleProjectsOperation>,
) -> Result<QueryStep<I, ListAccessibleProjectsOperation>, ValidationError> {
    if config.connection.provider != "huaweicloud" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<ListAccessibleProjectsOutput> {
    QueryAttempt::branch(
        branch,
        ListAccessibleProjectsOutput::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            "huaweicloud",
            "listAccessibleProjects",
            message,
        )),
    )
}
fn retry(
    kind: FailureKind,
    message: &str,
    delay: f64,
) -> QueryAttempt<ListAccessibleProjectsOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "huaweicloud", "listAccessibleProjects", message),
        delay,
    )
}
