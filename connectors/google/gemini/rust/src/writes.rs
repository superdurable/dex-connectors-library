// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, FileSearchStore, generated_definitions, stores::valid_name};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError},
    singledispatch::{DecisionKind, Fence},
};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::{sync::Arc, time::Instant};

/// Settings for a new, empty File Search store.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateFileSearchStoreInput {
    /// Human-readable name, one to 512 UTF-8 bytes.
    pub display_name: String,
    /// Optional model resource beginning with models/.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub embedding_model: String,
}
/// Delete one File Search store by its resource name.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct DeleteFileSearchStoreInput {
    /// Provider-assigned store resource name.
    pub name: String,
    /// Include documents in the deletion. Defaults to false.
    pub force: bool,
}
/// Provider-confirmed store deletion.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct DeleteFileSearchStoreOutput {
    /// Resource that was deleted or already absent.
    pub name: String,
}
struct StoreResponse {
    status: u16,
    body: Vec<u8>,
}
impl StoreResponse {
    fn confirms_refusal(&self) -> bool {
        if !matches!(
            self.status,
            400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422
        ) {
            return false;
        }
        let Ok(Value::Object(envelope)) = serde_json::from_slice(&self.body) else {
            return false;
        };
        let Some(error) = envelope.get("error") else {
            return false;
        };
        envelope.len() == 1
            && error.get("code").and_then(Value::as_u64) == Some(u64::from(self.status))
            && error
                .get("status")
                .and_then(Value::as_str)
                .is_some_and(|s| !s.is_empty())
    }
}
struct ExchangeError {
    kind: FailureKind,
    not_sent: bool,
}
impl Client {
    fn exchange_store(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        body: Option<Vec<u8>>,
        deadline: Option<Instant>,
    ) -> Result<StoreResponse, ExchangeError> {
        let mut request =
            self.provider_request(call, method, path)
                .map_err(|kind| ExchangeError {
                    kind,
                    not_sent: true,
                })?;
        if let Some(bytes) = body {
            request = request
                .header("Content-Type", "application/json")
                .body(bytes);
        }
        let mut response = match deadline {
            Some(limit) => self.http.send_traced_before(&request, limit),
            None => self.http.send_traced(&request),
        }
        .map_err(|error| ExchangeError {
            kind: FailureKind::Transport,
            not_sent: error.is_provably_not_sent(),
        })?;
        let status = response.status();
        if matches!(status, 429 | 503) {
            return Ok(StoreResponse {
                status,
                body: Vec::new(),
            });
        }
        let success = (200..300).contains(&status);
        let bytes = match providerhttp::read_bounded_body(
            &mut response,
            if success {
                self.max_response_bytes
            } else {
                65536
            },
        ) {
            Ok(bytes) => bytes,
            Err(ProviderHttpError::BodyTooLarge(_)) if !success => Vec::new(),
            Err(error) => {
                return Err(ExchangeError {
                    kind: if matches!(error, ProviderHttpError::BodyTooLarge(_)) {
                        FailureKind::ResponseTooLarge
                    } else {
                        FailureKind::Transport
                    },
                    not_sent: false,
                });
            }
        };
        Ok(StoreResponse {
            status,
            body: bytes,
        })
    }
}
fn failure(kind: FailureKind, message: &str) -> Failure {
    Failure::new(kind, "google", "fileSearchStores", message)
}
fn branch<T: Default>(id: &str, kind: FailureKind, message: &str) -> MutationAttempt<T> {
    MutationAttempt::branch(
        id,
        T::default(),
        Receipt::default(),
        Some(failure(kind, message)),
    )
}
fn retry<T>(kind: FailureKind, message: &str) -> MutationAttempt<T> {
    MutationAttempt::retry(failure(kind, message), 0.0)
}
fn unknown(kind: FailureKind, message: &str, exhausted: bool) -> MutationAttempt<FileSearchStore> {
    if exhausted {
        MutationAttempt::uncertain(
            FileSearchStore::default(),
            failure(kind, message),
            Receipt::default(),
        )
    } else {
        retry(kind, message)
    }
}
fn receipt(call: &Call<'_>, name: &str) -> Receipt {
    Receipt {
        provider: "google".into(),
        call_id: call.id.clone(),
        provider_object_id: name.into(),
        ..Receipt::default()
    }
}
fn created(call: &Call<'_>, store: FileSearchStore) -> MutationAttempt<FileSearchStore> {
    let receipt = receipt(call, &store.name);
    MutationAttempt::branch("created", store, receipt, None)
}

/// Safe mutation deleting a store after validating the provider's response.
pub struct DeleteFileSearchStoreOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteFileSearchStoreOperation {
    type Input = DeleteFileSearchStoreInput;
    type Output = DeleteFileSearchStoreOutput;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteFileSearchStore::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !valid_name(&input.name) {
            return branch("defect", FailureKind::Validation, "Invalid store name");
        }
        let path = format!(
            "/{}{}",
            input.name,
            if input.force { "?force=true" } else { "" }
        );
        let response = match self.0.exchange_store(call, "DELETE", &path, None, None) {
            Ok(response) => response,
            Err(error) if error.kind == FailureKind::Authentication => {
                return branch("defect", error.kind, "Gemini credentials unavailable");
            }
            Err(error) => return retry(error.kind, "Gemini delete outcome is unknown"),
        };
        match response.status {
            204 if response.body.is_empty() => {}
            200 if response.body.is_empty()
                || serde_json::from_slice::<Value>(&response.body)
                    .ok()
                    .and_then(|v| v.as_object().map(|o| !o.contains_key("error")))
                    == Some(true) => {}
            200 | 204 => return retry(FailureKind::Protocol, "Invalid Gemini delete response"),
            404 if response.confirms_refusal() => {}
            _ if response.confirms_refusal() => {
                return branch(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "Gemini rejected the deletion",
                );
            }
            _ => {
                return retry(
                    FailureKind::Availability,
                    "Gemini delete outcome is unconfirmed",
                );
            }
        }
        MutationAttempt::branch(
            "deleted",
            DeleteFileSearchStoreOutput {
                name: input.name.clone(),
            },
            receipt(call, &input.name),
            None,
        )
    }
}

/// Bounded creation, with recovery by provider ID across Execute attempts.
pub struct CreateFileSearchStoreOperation(pub(crate) Arc<Client>);
impl Mutation for CreateFileSearchStoreOperation {
    type Input = CreateFileSearchStoreInput;
    type Output = FileSearchStore;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateFileSearchStore::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !(1..=512).contains(&input.display_name.len())
            || input.display_name.contains(['\r', '\n'])
            || (!input.embedding_model.is_empty() && !input.embedding_model.starts_with("models/"))
        {
            return branch(
                "defect",
                FailureKind::Validation,
                "Invalid File Search store settings",
            );
        }
        let Ok(fence) = Fence::new(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return branch(
                "defect",
                FailureKind::LocalDefect,
                "Invalid creation checkpoint",
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return retry(
                FailureKind::Transport,
                "Store dispatch checkpoint is unavailable",
            );
        }
        let prior = decision.prior_send_upper_bound;
        let exhausted = decision.kind == DecisionKind::ReadBackRequired;
        if decision.kind != DecisionKind::SendAllowed
            && let Some(id) = decision
                .marker
                .as_ref()
                .map(|m| m.provider_id.as_str())
                .filter(|id| valid_name(id))
        {
            return self.read_back(call, id, exhausted);
        }
        if exhausted {
            return unknown(
                FailureKind::Availability,
                "Earlier creation cannot be confirmed",
                true,
            );
        }
        let exhausted = prior + 1 >= call.max_sends();
        let body = serde_json::to_vec(input).expect("store creation contains only strings");
        let checkpoint_retry = || {
            retry(
                FailureKind::Availability,
                "Store dispatch checkpoint unavailable",
            )
        };
        let Ok(result) = fence.dispatch(|deadline| {
            self.0.exchange_store(
                call,
                "POST",
                "/fileSearchStores",
                Some(body),
                Some(deadline),
            )
        }) else {
            return checkpoint_retry();
        };
        let response = match result {
            Err(error) if error.not_sent => {
                if fence.record_can_resend().is_err() {
                    return checkpoint_retry();
                }
                if prior == 0 && error.kind == FailureKind::Authentication {
                    return branch("defect", error.kind, "Gemini credentials unavailable");
                }
                return retry(error.kind, "Gemini create did not dispatch");
            }
            Err(error) => return unknown(error.kind, "Gemini creation is unconfirmed", exhausted),
            Ok(response) => response,
        };
        if matches!(response.status, 429 | 503) || (prior == 0 && response.confirms_refusal()) {
            if fence.record_can_resend().is_err() {
                return checkpoint_retry();
            }
            return match response.status {
                429 => retry(FailureKind::RateLimit, "Gemini rate limited creation"),
                503 => retry(FailureKind::Availability, "Gemini creation unavailable"),
                _ => branch(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "Gemini refused creation",
                ),
            };
        }
        if !(200..300).contains(&response.status) {
            return unknown(
                FailureKind::Availability,
                "Gemini creation is unconfirmed",
                exhausted,
            );
        }
        let Some(store) = serde_json::from_slice::<FileSearchStore>(&response.body)
            .ok()
            .filter(|v| valid_name(&v.name))
        else {
            return unknown(
                FailureKind::Protocol,
                "Invalid Gemini creation response",
                exhausted,
            );
        };
        // The provider's response confirms this store even if saving its ID fails.
        let _ = fence.record_provider_id(&store.name);
        created(call, store)
    }
}
impl CreateFileSearchStoreOperation {
    fn read_back(
        &self,
        call: &Call<'_>,
        id: &str,
        exhausted: bool,
    ) -> MutationAttempt<FileSearchStore> {
        match self
            .0
            .exchange_store(call, "GET", &format!("/{id}"), None, None)
        {
            Err(error) => unknown(
                if exhausted {
                    FailureKind::Availability
                } else {
                    error.kind
                },
                "Gemini store read-back failed",
                exhausted,
            ),
            Ok(response) if response.status == 200 => {
                match serde_json::from_slice::<FileSearchStore>(&response.body) {
                    Ok(store) if store.name == id => created(call, store),
                    _ => unknown(FailureKind::Protocol, "Invalid store read-back", exhausted),
                }
            }
            Ok(response) => unknown(
                if response.status == 404 {
                    FailureKind::NotFound
                } else {
                    FailureKind::Availability
                },
                "Store identity is unconfirmed",
                exhausted,
            ),
        }
    }
}

/// Bind the store create Mutation to the configured Step and connection.
pub fn new_create_file_search_store_step<I>(
    config: MutationStepConfig<I, CreateFileSearchStoreOperation>,
) -> Result<MutationStep<I, CreateFileSearchStoreOperation>, ValidationError> {
    if config.connection.provider != "google" {
        return Err(ValidationError::new("Gemini connection provider differs"));
    }
    MutationStep::new(config)
}

/// Bind the store delete Mutation to the configured Step and connection.
pub fn new_delete_file_search_store_step<I>(
    config: MutationStepConfig<I, DeleteFileSearchStoreOperation>,
) -> Result<MutationStep<I, DeleteFileSearchStoreOperation>, ValidationError> {
    if config.connection.provider != "google" {
        return Err(ValidationError::new("Gemini connection provider differs"));
    }
    MutationStep::new(config)
}
