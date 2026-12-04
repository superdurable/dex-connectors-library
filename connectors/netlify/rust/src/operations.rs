// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions as definitions, models::*};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, ValidationError, providerhttp,
};
use serde_json::Value;
use std::{sync::Arc, time::SystemTime};

/// List the first page of accessible sites.
pub struct ListSitesOperation(pub(crate) Arc<Client>);
impl Query for ListSitesOperation {
    type Input = ListSitesInput;
    type Output = SitesPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListSites::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let path: String = "/sites".into();
        self.0.execute(
            call,
            Request {
                operation: "listSites",
                method: "GET",
                path: &path,
                success: 200,
                branch: "listed",
            },
            |body| Some(SitesPage { sites: list(body)? }),
        )
    }
}
/// Bind the listSites Step to a named Netlify connection.
pub fn new_list_sites_step<I>(
    config: QueryStepConfig<I, ListSitesOperation>,
) -> Result<QueryStep<I, ListSitesOperation>, ValidationError> {
    if config.connection.provider != "netlify" {
        return Err(ValidationError::new("Netlify provider differs"));
    }
    QueryStep::new(config)
}

/// List deploys belonging to a site.
pub struct ListDeploysOperation(pub(crate) Arc<Client>);
impl Query for ListDeploysOperation {
    type Input = ListDeploysInput;
    type Output = DeploysPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListDeploys::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.site_id.trim().is_empty() {
            return QueryAttempt::branch(
                "defect",
                Self::Output::default(),
                Receipt::default(),
                Some(Failure::new(
                    FailureKind::Validation,
                    "netlify",
                    "listDeploys",
                    "siteId is required",
                )),
            );
        }
        let path: String = format!("/sites/{}/deploys", segment(&input.site_id));
        self.0.execute(
            call,
            Request {
                operation: "listDeploys",
                method: "GET",
                path: &path,
                success: 200,
                branch: "listed",
            },
            |body| {
                Some(DeploysPage {
                    deploys: list(body)?,
                })
            },
        )
    }
}
/// Bind the listDeploys Step to a named Netlify connection.
pub fn new_list_deploys_step<I>(
    config: QueryStepConfig<I, ListDeploysOperation>,
) -> Result<QueryStep<I, ListDeploysOperation>, ValidationError> {
    if config.connection.provider != "netlify" {
        return Err(ValidationError::new("Netlify provider differs"));
    }
    QueryStep::new(config)
}

/// Read the selected Netlify site.
pub struct GetSiteOperation(pub(crate) Arc<Client>);
impl Query for GetSiteOperation {
    type Input = GetSiteInput;
    type Output = Site;
    fn definition(&self) -> QueryDefinition {
        definitions::GetSite::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.site_id.trim().is_empty() {
            return QueryAttempt::branch(
                "defect",
                Self::Output::default(),
                Receipt::default(),
                Some(Failure::new(
                    FailureKind::Validation,
                    "netlify",
                    "getSite",
                    "siteId is required",
                )),
            );
        }
        let path: String = format!("/sites/{}", segment(&input.site_id));
        self.0.execute(
            call,
            Request {
                operation: "getSite",
                method: "GET",
                path: &path,
                success: 200,
                branch: "found",
            },
            site,
        )
    }
}
/// Bind the getSite Step to a named Netlify connection.
pub fn new_get_site_step<I>(
    config: QueryStepConfig<I, GetSiteOperation>,
) -> Result<QueryStep<I, GetSiteOperation>, ValidationError> {
    if config.connection.provider != "netlify" {
        return Err(ValidationError::new("Netlify provider differs"));
    }
    QueryStep::new(config)
}

/// Read one deploy belonging to a site.
pub struct GetDeployOperation(pub(crate) Arc<Client>);
impl Query for GetDeployOperation {
    type Input = GetDeployInput;
    type Output = Deploy;
    fn definition(&self) -> QueryDefinition {
        definitions::GetDeploy::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.site_id.trim().is_empty() || input.deploy_id.trim().is_empty() {
            return QueryAttempt::branch(
                "defect",
                Self::Output::default(),
                Receipt::default(),
                Some(Failure::new(
                    FailureKind::Validation,
                    "netlify",
                    "getDeploy",
                    "siteId and deployId are required",
                )),
            );
        }
        let path: String = format!(
            "/sites/{}/deploys/{}",
            segment(&input.site_id),
            segment(&input.deploy_id)
        );
        self.0.execute(
            call,
            Request {
                operation: "getDeploy",
                method: "GET",
                path: &path,
                success: 200,
                branch: "found",
            },
            deploy,
        )
    }
}
/// Bind the getDeploy Step to a named Netlify connection.
pub fn new_get_deploy_step<I>(
    config: QueryStepConfig<I, GetDeployOperation>,
) -> Result<QueryStep<I, GetDeployOperation>, ValidationError> {
    if config.connection.provider != "netlify" {
        return Err(ValidationError::new("Netlify provider differs"));
    }
    QueryStep::new(config)
}

/// Delete the selected Netlify site.
pub struct DeleteSiteOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteSiteOperation {
    type Input = DeleteSiteInput;
    type Output = DeletedSite;
    fn definition(&self) -> MutationDefinition {
        definitions::DeleteSite::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if input.site_id.trim().is_empty() {
            return MutationAttempt::branch(
                "defect",
                Self::Output::default(),
                Receipt::default(),
                Some(Failure::new(
                    FailureKind::Validation,
                    "netlify",
                    "deleteSite",
                    "siteId is required",
                )),
            );
        }
        let path: String = format!("/sites/{}", segment(&input.site_id));
        into_mutation(self.0.execute(
            call,
            Request {
                operation: "deleteSite",
                method: "DELETE",
                path: &path,
                success: 204,
                branch: "deleted",
            },
            |body| {
                body.is_empty().then(|| DeletedSite {
                    site_id: input.site_id.clone(),
                })
            },
        ))
    }
}
/// Bind the deleteSite Step to a named Netlify connection.
pub fn new_delete_site_step<I>(
    config: MutationStepConfig<I, DeleteSiteOperation>,
) -> Result<MutationStep<I, DeleteSiteOperation>, ValidationError> {
    if config.connection.provider != "netlify" {
        return Err(ValidationError::new("Netlify provider differs"));
    }
    MutationStep::new(config)
}

/// Cancel the selected Netlify deploy.
pub struct CancelDeployOperation(pub(crate) Arc<Client>);
impl Mutation for CancelDeployOperation {
    type Input = CancelDeployInput;
    type Output = Deploy;
    fn definition(&self) -> MutationDefinition {
        definitions::CancelDeploy::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if input.deploy_id.trim().is_empty() {
            return MutationAttempt::branch(
                "defect",
                Self::Output::default(),
                Receipt::default(),
                Some(Failure::new(
                    FailureKind::Validation,
                    "netlify",
                    "cancelDeploy",
                    "deployId is required",
                )),
            );
        }
        let path: String = format!("/deploys/{}/cancel", segment(&input.deploy_id));
        into_mutation(self.0.execute(
            call,
            Request {
                operation: "cancelDeploy",
                method: "POST",
                path: &path,
                success: 201,
                branch: "cancelled",
            },
            deploy,
        ))
    }
}
/// Bind the cancelDeploy Step to a named Netlify connection.
pub fn new_cancel_deploy_step<I>(
    config: MutationStepConfig<I, CancelDeployOperation>,
) -> Result<MutationStep<I, CancelDeployOperation>, ValidationError> {
    if config.connection.provider != "netlify" {
        return Err(ValidationError::new("Netlify provider differs"));
    }
    MutationStep::new(config)
}

struct Request<'a> {
    operation: &'static str,
    method: &'static str,
    path: &'a str,
    success: u16,
    branch: &'static str,
}

impl Client {
    fn execute<O: Default + serde::Serialize>(
        &self,
        call: &Call<'_>,
        request: Request<'_>,
        decode: impl FnOnce(&[u8]) -> Option<O>,
    ) -> QueryAttempt<O> {
        let failure =
            |kind, message: &str| Failure::new(kind, "netlify", request.operation, message);
        let retry = |kind, message: &str| QueryAttempt::retry(failure(kind, message), 0.0);
        let branch = |name, kind, message: &str| {
            QueryAttempt::branch(
                name,
                O::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let (mut response, token) =
            match self.send(call, request.operation, request.method, request.path) {
                Ok(exchange) => exchange,
                Err(error) if error.kind == FailureKind::Authentication => {
                    return QueryAttempt::branch(
                        "defect",
                        O::default(),
                        Receipt::default(),
                        Some(error),
                    );
                }
                Err(error) => return QueryAttempt::retry(error, 0.0),
            };
        let status = response.status();
        let message = format!("Netlify returned HTTP {status}");
        if matches!(status, 408 | 409 | 429 | 500..) {
            let seconds = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            let kind = if status == 429 {
                FailureKind::RateLimit
            } else {
                FailureKind::Availability
            };
            return QueryAttempt::retry(failure(kind, &message), seconds);
        }
        let reading = request.method == "GET";
        if status != request.success {
            if !reading
                && !providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
                    .ok()
                    .is_some_and(|body| definite_refusal(status, &body))
            {
                return retry(
                    FailureKind::Transport,
                    if request.method == "DELETE" {
                        "site deletion outcome is unknown"
                    } else {
                        "deploy cancellation outcome is unknown"
                    },
                );
            }
            let kind = match status {
                400 | 422 => FailureKind::Validation,
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                404 => FailureKind::NotFound,
                _ => FailureKind::ProviderRejection,
            };
            return branch(
                if status == 404 && request.operation != "listSites" {
                    "notFound"
                } else {
                    "providerRejected"
                },
                kind,
                &message,
            );
        }
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes);
        let oversized_or_interrupted = body.is_err();
        if reading {
            match &body {
                Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                    return branch(
                        "invalidResponse",
                        FailureKind::ResponseTooLarge,
                        "response exceeded the configured limit",
                    );
                }
                Err(_) => return retry(FailureKind::Availability, "response was interrupted"),
                Ok(_) => {}
            }
        }
        if let Some(value) = body.ok().and_then(|bytes| decode(&bytes)).filter(|v| {
            serde_json::to_value(v)
                .is_ok_and(|document| !contains_credential(&document, token.reveal()))
        }) {
            return QueryAttempt::branch(request.branch, value, Receipt::default(), None);
        }
        if reading {
            branch(
                "invalidResponse",
                FailureKind::Protocol,
                "response was malformed",
            )
        } else {
            retry(
                FailureKind::Protocol,
                if request.method == "DELETE" {
                    "site deletion receipt is contradictory"
                } else if oversized_or_interrupted {
                    "response was malformed or oversized"
                } else {
                    "response was malformed"
                },
            )
        }
    }
}

fn contains_credential(value: &Value, token: &str) -> bool {
    match value {
        Value::String(text) => text.contains(token),
        Value::Array(items) => items.iter().any(|v| contains_credential(v, token)),
        Value::Object(fields) => fields.values().any(|v| contains_credential(v, token)),
        _ => false,
    }
}
fn definite_refusal(status: u16, body: &[u8]) -> bool {
    if !matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422) {
        return false;
    }
    let Ok(Value::Object(fields)) = serde_json::from_slice(body) else {
        return false;
    };
    fields
        .get("id")
        .is_none_or(|id| id.is_null() || id.as_str() == Some(""))
        && fields
            .get("message")
            .and_then(Value::as_str)
            .is_some_and(|message| !message.trim().is_empty())
}
fn into_mutation<O>(attempt: QueryAttempt<O>) -> MutationAttempt<O> {
    match attempt {
        QueryAttempt::Branch {
            branch,
            value,
            receipt,
            failure,
        } => MutationAttempt::branch(branch, value, receipt, failure),
        QueryAttempt::Retry {
            failure,
            retry_after_seconds,
        } => MutationAttempt::retry(failure, retry_after_seconds),
    }
}

fn segment(value: &str) -> String {
    use percent_encoding::{NON_ALPHANUMERIC, utf8_percent_encode};
    const ESCAPE: &percent_encoding::AsciiSet = &NON_ALPHANUMERIC
        .remove(b'-')
        .remove(b'.')
        .remove(b'_')
        .remove(b'~')
        .remove(b'$')
        .remove(b'&')
        .remove(b'+')
        .remove(b':')
        .remove(b'=')
        .remove(b'@');
    utf8_percent_encode(value, ESCAPE).to_string()
}

fn list<T: serde::de::DeserializeOwned + Default>(body: &[u8]) -> Option<Vec<T>> {
    let records: Vec<Option<T>> = serde_json::from_slice(body).ok()?;
    Some(records.into_iter().map(Option::unwrap_or_default).collect())
}
fn site(body: &[u8]) -> Option<Site> {
    let site: Site = serde_json::from_slice(body).ok()?;
    (!site.id.is_empty()).then_some(site)
}
fn deploy(body: &[u8]) -> Option<Deploy> {
    let document: Value = serde_json::from_slice(body).ok()?;
    if !document["error"].is_null() {
        return None;
    }
    let deploy: Deploy = serde_json::from_value(document).ok()?;
    (!deploy.id.is_empty()).then_some(deploy)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn path_segment_preserves_go_path_escape_semantics() {
        assert_eq!(
            segment("a/b c!'()*$&+=:@"),
            "a%2Fb%20c%21%27%28%29%2A$&+=:@"
        );
    }

    #[test]
    fn deploy_lists_allow_null_fields_and_details_require_a_consistent_id() {
        let records = list::<Deploy>(br#"[null,{"id":"deploy","state":null}]"#).unwrap();
        assert_eq!(records[0], Deploy::default());
        assert_eq!(records[1].state, "");
        assert!(deploy(br#"{"id":"deploy","error":{"message":"conflict"}}"#).is_none());
        assert!(site(br#"{"name":"missing id"}"#).is_none());
    }

    #[test]
    fn credentials_in_decoded_fields_are_detected() {
        let value = site(br#"{"id":"site","name":"token\u002dvalue"}"#).unwrap();
        assert!(contains_credential(
            &serde_json::to_value(value).unwrap(),
            "token-value"
        ));
    }
}
