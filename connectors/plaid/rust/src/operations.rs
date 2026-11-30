// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions as definitions, item_response::*, models::*};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, ValidationError, providerhttp::*,
};
use serde_json::{Value, json};
use std::{sync::Arc, time::SystemTime};

enum PostFailure {
    MissingCredentials,
    Retry(FailureKind, &'static str, f64),
}
struct ItemResponse {
    status: u16,
    body: Result<Vec<u8>, ProviderHttpError>,
}
impl Client {
    fn post_item(&self, call: &Call<'_>, path: &str) -> Result<ItemResponse, PostFailure> {
        let credentials = self
            .credentials
            .resolve(call)
            .map_err(|_| PostFailure::MissingCredentials)?;
        if !is_header_safe_credential(credentials.client_id.reveal())
            || !is_header_safe_credential(credentials.secret.reveal())
            || credentials.access_token.reveal().is_empty()
        {
            return Err(PostFailure::MissingCredentials);
        }
        let request = ProviderHttpRequest::new("POST", format!("{}{path}", self.base_url))
            .header("Accept", "application/json")
            .header("Content-Type", "application/json")
            .header("Plaid-Client-Id", credentials.client_id.reveal())
            .header("Plaid-Secret", credentials.secret.reveal())
            .body(json!({"access_token":credentials.access_token.reveal()}).to_string());
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| PostFailure::Retry(FailureKind::Transport, "Plaid request failed", 0.0))?;
        let status = response.status();
        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match status {
            429 => Err(PostFailure::Retry(
                FailureKind::RateLimit,
                "Plaid rate limited the request",
                delay,
            )),
            408 | 500.. => Err(PostFailure::Retry(
                FailureKind::Availability,
                "Plaid is temporarily unavailable",
                delay,
            )),
            _ => Ok(ItemResponse {
                status,
                body: read_bounded_body(&mut response, self.max_response_bytes),
            }),
        }
    }

    fn query_item<T: Default>(
        &self,
        call: &Call<'_>,
        path: &str,
        operation: &str,
        decode: impl FnOnce(&Value) -> Option<T>,
        protocol_message: &str,
    ) -> QueryAttempt<T> {
        let response = match self.post_item(call, path) {
            Err(PostFailure::MissingCredentials) => {
                return query_branch(
                    operation,
                    "defect",
                    FailureKind::Authentication,
                    "Plaid credentials are unavailable or invalid",
                );
            }
            Err(PostFailure::Retry(kind, message, delay)) => {
                return QueryAttempt::retry(Failure::new(kind, "plaid", operation, message), delay);
            }
            Ok(response) => response,
        };
        let document = response.document();
        if response.status == 404 || response.outcome().absent() {
            return query_branch(
                operation,
                "notFound",
                FailureKind::NotFound,
                "Plaid did not expose the Item",
            );
        }
        if response.status != 200 {
            return query_branch(
                operation,
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("Plaid rejected HTTP {}", response.status),
            );
        }
        match response.body {
            Err(ProviderHttpError::BodyTooLarge(_)) => query_branch(
                operation,
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "Plaid response exceeded the configured limit",
            ),
            Err(_) => QueryAttempt::retry(
                Failure::new(
                    FailureKind::Transport,
                    "plaid",
                    operation,
                    "Plaid response was interrupted",
                ),
                0.0,
            ),
            Ok(_) => match decode(&document) {
                Some(value) => QueryAttempt::branch("found", value, Receipt::default(), None),
                None => query_branch(
                    operation,
                    "invalidResponse",
                    FailureKind::Protocol,
                    protocol_message,
                ),
            },
        }
    }
}
impl ItemResponse {
    fn outcome(&self) -> ItemOutcome {
        self.body
            .as_deref()
            .map(ItemOutcome::decode)
            .unwrap_or_default()
    }
    fn document(&self) -> Value {
        self.body
            .as_ref()
            .ok()
            .and_then(|bytes| serde_json::from_str(&String::from_utf8_lossy(bytes)).ok())
            .unwrap_or(Value::Null)
    }
}

fn query_branch<T: Default>(
    operation: &str,
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<T> {
    QueryAttempt::branch(
        branch,
        T::default(),
        Receipt::default(),
        Some(Failure::new(kind, "plaid", operation, message)),
    )
}

/// Read the account IDs, types and subtypes for the linked Item.
pub struct GetAccountsOperation(pub(crate) Arc<Client>);
impl Query for GetAccountsOperation {
    type Input = GetAccountsInput;
    type Output = AccountsSnapshot;
    fn definition(&self) -> QueryDefinition {
        definitions::GetAccounts::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !valid_item_id(&input.item_id) {
            return query_branch(
                "getAccounts",
                "defect",
                FailureKind::Validation,
                "Item ID must be 1–128 URL-safe characters",
            );
        }
        self.0.query_item(
            call,
            "/accounts/get",
            "getAccounts",
            |document| decode_accounts(document, &input.item_id),
            "Plaid returned invalid accounts JSON",
        )
    }
}
/// Bind the getAccounts Step to its manifest retry policy and application branch targets.
pub fn new_get_accounts_step<I>(
    config: QueryStepConfig<I, GetAccountsOperation>,
) -> Result<QueryStep<I, GetAccountsOperation>, ValidationError> {
    if config.connection.provider != "plaid" {
        return Err(ValidationError::new("Plaid connection provider differs"));
    }
    QueryStep::new(config)
}

/// Read the identity and products for the linked Item.
pub struct GetItemOperation(pub(crate) Arc<Client>);
impl Query for GetItemOperation {
    type Input = GetItemInput;
    type Output = ItemSummary;
    fn definition(&self) -> QueryDefinition {
        definitions::GetItem::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query_item(
            call,
            "/item/get",
            "getItem",
            decode_item,
            "Plaid returned invalid Item JSON",
        )
    }
}
/// Bind the getItem Step to its manifest retry policy and application branch targets.
pub fn new_get_item_step<I>(
    config: QueryStepConfig<I, GetItemOperation>,
) -> Result<QueryStep<I, GetItemOperation>, ValidationError> {
    if config.connection.provider != "plaid" {
        return Err(ValidationError::new("Plaid connection provider differs"));
    }
    QueryStep::new(config)
}

/// Disconnect the linked Item and invalidate its access token.
pub struct RemoveItemOperation(pub(crate) Arc<Client>);
impl Mutation for RemoveItemOperation {
    type Input = RemoveItemInput;
    type Output = ItemRemoval;
    fn definition(&self) -> MutationDefinition {
        definitions::RemoveItem::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> MutationAttempt<Self::Output> {
        let failed = |kind, msg: &str| Failure::new(kind, "plaid", "removeItem", msg);
        let branch = |id: &str, kind, msg: &str| {
            MutationAttempt::branch(
                id,
                ItemRemoval::default(),
                Receipt::default(),
                Some(failed(kind, msg)),
            )
        };
        let removed = || {
            MutationAttempt::branch(
                "removed",
                ItemRemoval { removed: true },
                Receipt::default(),
                None,
            )
        };
        let response = match self.0.post_item(call, "/item/remove") {
            Err(PostFailure::MissingCredentials) => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Plaid credentials are unavailable or invalid",
                );
            }
            Err(PostFailure::Retry(kind, message, delay)) => {
                return MutationAttempt::retry(failed(kind, message), delay);
            }
            Ok(response) => response,
        };
        let outcome = response.outcome();
        if outcome.absent() {
            return removed();
        }
        if response.status != 200 {
            if matches!(
                response.status,
                400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422
            ) && outcome.rejected()
            {
                return branch(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    &format!("Plaid rejected HTTP {}", response.status),
                );
            }
            return MutationAttempt::retry(
                failed(
                    FailureKind::Transport,
                    "Plaid Item removal outcome is unknown",
                ),
                0.0,
            );
        }
        if response.body.is_err() {
            return MutationAttempt::retry(
                failed(FailureKind::Transport, "Plaid response was interrupted"),
                0.0,
            );
        }
        if outcome.removed {
            return removed();
        }
        MutationAttempt::retry(
            failed(
                FailureKind::Protocol,
                "Plaid Item removal confirmation is incomplete",
            ),
            0.0,
        )
    }
}
/// Bind the removeItem Step to its manifest retry policy and application branch targets.
pub fn new_remove_item_step<I>(
    config: MutationStepConfig<I, RemoveItemOperation>,
) -> Result<MutationStep<I, RemoveItemOperation>, ValidationError> {
    if config.connection.provider != "plaid" {
        return Err(ValidationError::new("Plaid connection provider differs"));
    }
    MutationStep::new(config)
}
