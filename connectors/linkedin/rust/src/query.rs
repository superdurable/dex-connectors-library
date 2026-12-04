// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, ProfileClaims, generated_definitions, profile};
use dex_connectors_sdk::{
    self as sdk, Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep,
    QueryStepConfig, Receipt, SecretString, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

/// Select the member represented by the connection access token.
#[derive(Default, Debug, Clone, Serialize, Deserialize)]
pub struct GetAuthenticatedProfileInput {}
/// Bounded member identity returned only when LinkedIn verifies the email address.
#[derive(Default, Debug, Clone, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AuthenticatedProfile {
    /// Member identifier scoped to the LinkedIn application.
    pub subject: String,
    /// Member's full name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub name: String,
    /// Given name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub given_name: String,
    /// Family name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub family_name: String,
    /// Current HTTPS picture URL.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub picture_url: String,
    /// Member locale.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub locale: String,
    /// Verified email in canonical lowercase form.
    pub verified_email: String,
}

#[derive(Debug)]
pub(super) enum RequestFailure {
    Credentials,
    Unavailable,
}
pub(super) struct UserInfoResponse {
    pub status: u16,
    pub retry_after: String,
    pub receipt: Receipt,
    pub body: Option<Vec<u8>>,
    token: SecretString,
}
impl UserInfoResponse {
    pub fn claims(&self) -> Result<ProfileClaims, profile::InvalidProfile> {
        let claims = profile::decode(
            self.body
                .as_deref()
                .ok_or(profile::InvalidProfile::Malformed)?,
        )?;
        if [
            &claims.subject,
            &claims.name,
            &claims.given_name,
            &claims.family_name,
            &claims.email,
            &claims.picture_url,
            &claims.locale,
        ]
        .iter()
        .any(|v| v.contains(self.token.reveal()))
        {
            return Err(profile::InvalidProfile::Malformed);
        }
        Ok(claims)
    }
}
impl Client {
    /// Bind the UserInfo query to this connection.
    pub fn get_authenticated_profile(self: &Arc<Self>) -> GetAuthenticatedProfileOperation {
        GetAuthenticatedProfileOperation(self.clone())
    }
    pub(super) fn read_user_info(
        &self,
        call: &Call<'_>,
    ) -> Result<UserInfoResponse, RequestFailure> {
        let credential = sdk::resolve_credential(&*self.credentials, call, &self.refresh)
            .map_err(|_| RequestFailure::Credentials)?;
        if !valid_token(credential.access_token.reveal()) {
            return Err(RequestFailure::Credentials);
        }
        let response = self.send_user_info(credential.access_token)?;
        if response.status == 401
            && response.body.is_some()
            && self.credentials.supports_refresh_after_rejection()
            && let Ok(next) =
                sdk::resolve_credential_after_rejection(&*self.credentials, call, &self.refresh)
            && valid_token(next.access_token.reveal())
        {
            return self.send_user_info(next.access_token);
        }
        Ok(response)
    }
    fn send_user_info(&self, token: SecretString) -> Result<UserInfoResponse, RequestFailure> {
        let request = ProviderHttpRequest::new("GET", &self.endpoint)
            .header("Authorization", format!("Bearer {}", token.reveal()))
            .header("Accept", "application/json")
            .header("User-Agent", "superdurable-dex-linkedin-connector/0.1");
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| RequestFailure::Unavailable)?;
        let id = ["X-LI-UUID", "X-RestLi-Id", "X-Request-Id"]
            .iter()
            .filter_map(|k| response.headers().get(k))
            .map(str::trim)
            .find(|s| {
                (1..=128).contains(&s.len())
                    && s.bytes()
                        .all(|b| b.is_ascii_alphanumeric() || b"-_.:/".contains(&b))
                    && !s.contains(token.reveal())
            })
            .unwrap_or("")
            .into();
        let status = response.status();
        let retry_after = response
            .headers()
            .get("Retry-After")
            .unwrap_or("")
            .to_owned();
        let body = match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(bytes) => Some(bytes),
            Err(ProviderHttpError::BodyTooLarge(_)) => None,
            Err(_) => return Err(RequestFailure::Unavailable),
        };
        Ok(UserInfoResponse {
            status,
            retry_after,
            receipt: Receipt {
                provider_request_id: id,
                ..Receipt::default()
            },
            body,
            token,
        })
    }
}
fn valid_token(token: &str) -> bool {
    !token.is_empty() && providerhttp::is_header_safe_credential(token)
}
/// Read the authenticated LinkedIn member through a Dex Query Step.
pub struct GetAuthenticatedProfileOperation(Arc<Client>);
impl Query for GetAuthenticatedProfileOperation {
    type Input = GetAuthenticatedProfileInput;
    type Output = AuthenticatedProfile;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetAuthenticatedProfile::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let response = match self.0.read_user_info(call) {
            Ok(r) => r,
            Err(RequestFailure::Credentials) => {
                return failed("defect", FailureKind::Authentication, Receipt::default());
            }
            Err(RequestFailure::Unavailable) => {
                return QueryAttempt::retry(failure(FailureKind::Availability), 0.0);
            }
        };
        if response.body.is_none() {
            return failed(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                response.receipt,
            );
        }
        match response.status {
            401 => {
                return failed(
                    "authorizationRevoked",
                    FailureKind::Authentication,
                    response.receipt,
                );
            }
            403 => {
                return failed(
                    "insufficientScope",
                    FailureKind::Authorization,
                    response.receipt,
                );
            }
            404 => return failed("notFound", FailureKind::NotFound, response.receipt),
            429 => {
                return QueryAttempt::retry(
                    failure(FailureKind::RateLimit),
                    response
                        .retry_after
                        .parse::<i64>()
                        .ok()
                        .filter(|n| *n > 0)
                        .unwrap_or(60) as f64,
                );
            }
            500.. => return QueryAttempt::retry(failure(FailureKind::Availability), 0.0),
            200..=299 => {}
            _ => {
                return failed(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    response.receipt,
                );
            }
        }
        let Ok(claims) = response.claims() else {
            return failed("invalidResponse", FailureKind::Protocol, response.receipt);
        };
        if !claims.email_verified || claims.email.is_empty() {
            return failed(
                "verifiedEmailRequired",
                FailureKind::Authentication,
                response.receipt,
            );
        }
        QueryAttempt::branch(
            "profileLoaded",
            AuthenticatedProfile {
                subject: claims.subject,
                name: claims.name,
                given_name: claims.given_name,
                family_name: claims.family_name,
                picture_url: claims.picture_url,
                locale: claims.locale,
                verified_email: claims.email,
            },
            response.receipt,
            None,
        )
    }
}
fn failed(branch: &str, kind: FailureKind, receipt: Receipt) -> QueryAttempt<AuthenticatedProfile> {
    QueryAttempt::branch(
        branch,
        AuthenticatedProfile::default(),
        receipt,
        Some(failure(kind)),
    )
}
fn failure(kind: FailureKind) -> Failure {
    Failure::new(
        kind,
        "linkedin",
        "getAuthenticatedProfile",
        "LinkedIn UserInfo request failed",
    )
}
/// Bind the verified profile query to its typed input and configured branch targets.
pub fn new_get_authenticated_profile_step<I>(
    config: QueryStepConfig<I, GetAuthenticatedProfileOperation>,
) -> Result<QueryStep<I, GetAuthenticatedProfileOperation>, ValidationError> {
    if config.connection.provider != "linkedin" {
        return Err(ValidationError::new("LinkedIn connection provider differs"));
    }
    QueryStep::new(config)
}
