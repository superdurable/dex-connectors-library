// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::generated_definitions::UpsertObject;
use crate::records::{envelope, page, record, valid_id};
use crate::transport::{Exchange, Rejection};
use crate::writes::{
    WriteFields, definite_write_refusal, encode_write_body, mutation_attempt, retry,
    validate_write_fields,
};
use crate::{CRMObject, Client, Credentials};
use dex_connectors_sdk::singledispatch::{DecisionKind, Fence};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use regex::Regex;
use serde::{Deserialize, Serialize};
use serde_json::{json, value::to_raw_value};
use std::{
    net::IpAddr,
    sync::Arc,
    time::{Duration, Instant},
};

/// Creates or updates one person by email or organization by exact name.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpsertObjectInput {
    /// Collection name: persons or organizations.
    pub object_type: String,
    /// Identity field: email for persons, name for organizations.
    pub id_property: String,
    /// Email address or organization name, matched case-insensitively.
    pub id_value: String,
    /// Standard fields. A person requires name. The operation writes its identity on create.
    pub fields: WriteFields,
    /// Custom fields, keyed by their 40-character provider key.
    pub custom_fields: WriteFields,
}

/// Full record returned by upsert, or the matched IDs when the identity is ambiguous.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct UpsertedObject {
    /// Record returned by Pipedrive.
    pub object: CRMObject,
    /// Whether this attempt created the record. A later attempt can recover it with this flag false.
    pub created: bool,
    /// Matching records on the multipleMatches branch.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub matching_ids: Vec<String>,
}

/// Resolves an exact identity before any create and tracks possible sends across retries.
pub struct UpsertObjectOperation(Arc<Client>);

impl Client {
    /// Bind the identity upsert operation.
    pub fn upsert_object(self: &Arc<Self>) -> UpsertObjectOperation {
        UpsertObjectOperation(self.clone())
    }
}

/// Bind the Pipedrive identity upsert to a Dex Step with its configured branch targets.
pub fn new_upsert_object_step<Input>(
    config: MutationStepConfig<Input, UpsertObjectOperation>,
) -> Result<MutationStep<Input, UpsertObjectOperation>, ValidationError> {
    if config.connection.provider != "pipedrive" {
        return Err(ValidationError::new(
            "Pipedrive connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

const OPERATION: &str = "upsertObject";

impl Mutation for UpsertObjectOperation {
    type Input = UpsertObjectInput;
    type Output = UpsertedObject;

    fn definition(&self) -> MutationDefinition {
        UpsertObject::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<UpsertedObject> {
        let Ok(fence) = Fence::new(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return defect(
                FailureKind::LocalDefect,
                "The dispatch checkpoint could not be opened",
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return checkpoint_retry();
        }
        let requests = match Requests::new(input) {
            Ok(requests) => requests,
            Err(message) => return defect(FailureKind::Validation, message),
        };
        let earlier =
            decision.kind != DecisionKind::SendAllowed || decision.prior_send_upper_bound > 0;
        let saved_id = decision
            .marker
            .as_ref()
            .filter(|marker| marker.call_id == call.id)
            .map(|marker| marker.provider_id.as_str())
            .filter(|id| !id.is_empty());
        let deadline = Instant::now() + Duration::from_secs(25);
        let credentials = match self.0.resolve(call) {
            Ok(credentials) => credentials,
            Err(error) => {
                if !earlier && fence.record_not_sent().is_err() {
                    return checkpoint_retry();
                }
                return match error {
                    Rejection::Branch(_, kind, message) if earlier => uncertain(
                        kind,
                        message,
                        Receipt {
                            provider_object_id: saved_id
                                .filter(|id| valid_id(id))
                                .unwrap_or_default()
                                .into(),
                            ..Receipt::default()
                        },
                    ),
                    error => mutation_attempt(error, OPERATION, Receipt::default()),
                };
            }
        };
        let mut attempt = UpsertAttempt {
            client: &self.0,
            call,
            input,
            requests,
            fence,
            earlier,
            credentials,
            deadline,
        };
        attempt.run(
            saved_id.filter(|_| earlier),
            decision.kind != DecisionKind::ReadBackRequired,
        )
    }
}

struct UpsertAttempt<'a> {
    client: &'a Client,
    call: &'a Call<'a>,
    input: &'a UpsertObjectInput,
    requests: Requests,
    fence: Fence<'a>,
    earlier: bool,
    credentials: Credentials,
    deadline: Instant,
}

impl UpsertAttempt<'_> {
    fn run(&mut self, saved_id: Option<&str>, can_create: bool) -> MutationAttempt<UpsertedObject> {
        if let Some(id) = saved_id {
            if !valid_id(id) {
                return uncertain(
                    FailureKind::Protocol,
                    "The saved record ID is invalid",
                    Receipt::default(),
                );
            }
            let (object, receipt) = match self.fetch_record(id, false) {
                Ok(result) => result,
                Err(problem) => return self.finish_lookup_failure(problem),
            };
            return if self.requests.update_body.is_some() {
                self.update_match(id)
            } else {
                completed(object, false, receipt)
            };
        }
        let (ids, more, receipt) = match self.search_matches() {
            Ok(found) => found,
            Err(problem) => return self.finish_lookup_failure(problem),
        };
        if ids.len() > 1 || more {
            let message = "Pipedrive search returned several records for the identity";
            if self.earlier {
                return uncertain(FailureKind::Conflict, message, receipt);
            }
            return MutationAttempt::branch(
                "multipleMatches",
                UpsertedObject {
                    matching_ids: ids,
                    ..UpsertedObject::default()
                },
                receipt,
                Some(failure(FailureKind::Conflict, message)),
            );
        }
        if let Some(id) = ids.first() {
            return self.update_match(id);
        }
        if !can_create {
            return uncertain(
                FailureKind::Transport,
                "Earlier creates reached the send cap and no matching record was found",
                receipt,
            );
        }
        self.create_record()
    }

    fn search_matches(&mut self) -> Result<(Vec<String>, bool, Receipt), LookupProblem> {
        let exchange = self
            .client
            .exchange_with_credentials(
                self.call,
                &mut self.credentials,
                "GET",
                &self.requests.search_path,
                None,
                self.deadline,
            )
            .map_err(LookupProblem::without_response)?;
        let receipt = exchange.receipt("");
        if let Some(error) = exchange.rejection(false) {
            return Err(LookupProblem::new(error, receipt));
        }
        let page = page(&exchange.body, &self.input.object_type, true)
            .ok_or_else(|| LookupProblem::new(malformed(), exchange.receipt("")))?;
        let is_person = self.input.object_type == "persons";
        let matcher = &self.requests.identity_matcher;
        let ids = page
            .objects
            .into_iter()
            .filter(|object| {
                if is_person {
                    object
                        .emails
                        .iter()
                        .any(|email| matcher.is_match(email.trim()))
                } else {
                    matcher.is_match(object.name.trim())
                }
            })
            .map(|object| object.id)
            .collect();
        Ok((ids, !page.next_cursor.is_empty(), receipt))
    }

    fn fetch_record(
        &mut self,
        id: &str,
        should_update: bool,
    ) -> Result<(CRMObject, Receipt), LookupProblem> {
        let body = if should_update {
            self.requests.update_body.as_deref()
        } else {
            None
        };
        let method = if body.is_some() { "PATCH" } else { "GET" };
        let path = format!("/api/v2/{}/{id}", self.input.object_type);
        let exchange = self
            .client
            .exchange_with_credentials(
                self.call,
                &mut self.credentials,
                method,
                &path,
                body,
                self.deadline,
            )
            .map_err(|error| {
                LookupProblem::new(
                    error,
                    Receipt {
                        provider_object_id: id.into(),
                        ..Receipt::default()
                    },
                )
            })?;
        let receipt = exchange.receipt(id);
        if let Some(error) = exchange.rejection(false) {
            let error = match error {
                Rejection::Branch("providerRejected", kind, _)
                    if body.is_some() && !definite_write_refusal(exchange.status, kind) =>
                {
                    Rejection::Retry(kind, "Pipedrive update outcome is unknown", 0.0)
                }
                error => error,
            };
            return Err(LookupProblem::new(error, receipt));
        }
        let object = record_from_exchange(&exchange, &self.input.object_type)
            .filter(|object| object.id == id)
            .ok_or_else(|| LookupProblem::new(malformed(), exchange.receipt(id)))?;
        Ok((object, receipt))
    }

    fn update_match(&mut self, id: &str) -> MutationAttempt<UpsertedObject> {
        match self.fetch_record(id, true) {
            Ok((object, receipt)) => completed(object, false, receipt),
            Err(problem) => self.finish_lookup_failure(problem),
        }
    }

    fn finish_lookup_failure(
        &self,
        LookupProblem(error, receipt): LookupProblem,
    ) -> MutationAttempt<UpsertedObject> {
        let receipt = *receipt;
        if self.earlier {
            if let Rejection::Branch(_, kind, message) = error {
                return uncertain(kind, message, receipt);
            }
        } else if matches!(error, Rejection::Retry(..) | Rejection::NotSent)
            && self.fence.record_not_sent().is_err()
        {
            return checkpoint_retry();
        }
        mutation_attempt(error, OPERATION, receipt)
    }

    fn create_record(&mut self) -> MutationAttempt<UpsertedObject> {
        let path = format!("/api/v2/{}", self.input.object_type);
        let exchange = match self.fence.dispatch(|deadline| {
            self.client.exchange_once(
                &self.credentials,
                "POST",
                &path,
                Some(&self.requests.create_body),
                deadline.min(self.deadline),
            )
        }) {
            Err(_) => return checkpoint_retry(),
            Ok(Err(Rejection::NotSent)) => {
                return self.retry_after_refusal(
                    FailureKind::Transport,
                    "Pipedrive create was not sent",
                    0.0,
                );
            }
            Ok(Err(Rejection::Branch(_, kind, message))) if self.earlier => {
                return uncertain(kind, message, Receipt::default());
            }
            Ok(Err(error)) => return mutation_attempt(error, OPERATION, Receipt::default()),
            Ok(Ok(exchange)) => exchange,
        };
        let mut receipt = exchange.receipt("");
        if exchange.status == 401 && self.client.renew(self.call, &self.credentials).is_some() {
            return self.retry_after_refusal(
                FailureKind::Authentication,
                "Pipedrive OAuth token was renewed",
                0.0,
            );
        }
        if let Some(error) = exchange.rejection(false) {
            if (200..300).contains(&exchange.status) {
                return self.confirm_accepted_create(receipt);
            }
            return match error {
                Rejection::Retry(kind, message, delay)
                    if kind == FailureKind::RateLimit || exchange.status == 503 =>
                {
                    self.retry_after_refusal(kind, message, delay)
                }
                Rejection::Branch(_, kind, message)
                    if definite_write_refusal(exchange.status, kind) =>
                {
                    if self.earlier {
                        uncertain(kind, message, receipt)
                    } else if self.fence.record_can_resend().is_err() {
                        checkpoint_retry()
                    } else {
                        mutation_attempt(
                            Rejection::branch("providerRejected", kind, message),
                            OPERATION,
                            receipt,
                        )
                    }
                }
                Rejection::Branch(_, kind, message) => retry(OPERATION, kind, message, 0.0),
                error => mutation_attempt(error, OPERATION, receipt),
            };
        }
        if let Some(object) = record_from_exchange(&exchange, &self.input.object_type) {
            // A valid response confirms creation even if its optional checkpoint fails.
            let _ = self.fence.record_provider_id(&object.id);
            receipt.provider_object_id = object.id.clone();
            return completed(object, true, receipt);
        }
        self.confirm_accepted_create(receipt)
    }

    fn confirm_accepted_create(&mut self, mut receipt: Receipt) -> MutationAttempt<UpsertedObject> {
        let Ok((ids, false, _)) = self.search_matches() else {
            return uncertain(
                FailureKind::Protocol,
                "Identity lookup could not confirm the accepted create",
                receipt,
            );
        };
        let [id] = ids.as_slice() else {
            return uncertain(
                FailureKind::Protocol,
                "Identity lookup did not confirm exactly one record",
                receipt,
            );
        };
        let saved = self.fence.record_provider_id(id).is_ok();
        match self.fetch_record(id, false) {
            Ok((object, _)) => {
                receipt.provider_object_id = object.id.clone();
                completed(object, true, receipt)
            }
            Err(LookupProblem(Rejection::Branch(_, kind, message), _)) => {
                uncertain(kind, message, receipt)
            }
            Err(LookupProblem(error, _)) if saved => mutation_attempt(error, OPERATION, receipt),
            Err(LookupProblem(Rejection::Retry(kind, message, _), _)) => {
                uncertain(kind, message, receipt)
            }
            Err(_) => uncertain(
                FailureKind::Transport,
                "The accepted record could not be read",
                receipt,
            ),
        }
    }

    fn retry_after_refusal(
        &self,
        kind: FailureKind,
        message: impl Into<String>,
        delay: f64,
    ) -> MutationAttempt<UpsertedObject> {
        if self.fence.record_can_resend().is_err() {
            return checkpoint_retry();
        }
        retry(OPERATION, kind, message, delay)
    }
}

struct LookupProblem(Rejection, Box<Receipt>);

impl LookupProblem {
    fn new(error: Rejection, receipt: Receipt) -> Self {
        Self(error, Box::new(receipt))
    }

    fn without_response(error: Rejection) -> Self {
        Self::new(error, Receipt::default())
    }
}

struct Requests {
    search_path: String,
    identity_matcher: Regex,
    create_body: Vec<u8>,
    update_body: Option<Vec<u8>>,
}

impl Requests {
    fn new(input: &UpsertObjectInput) -> Result<Self, &'static str> {
        validate_write_fields(&input.fields, &input.custom_fields)?;
        let (identity_key, identity) =
            match (input.object_type.as_str(), input.id_property.as_str()) {
                ("persons", "email")
                    if valid_plain_email(&input.id_value)
                        && !input.fields.contains_key("emails")
                        && input
                            .fields
                            .get("name")
                            .and_then(|value| serde_json::from_str::<String>(value.get()).ok())
                            .is_some_and(|name| !name.trim().is_empty()) =>
                {
                    (
                        "emails",
                        to_raw_value(
                            &json!([{"value": input.id_value, "primary": true, "label": "work"}]),
                        ),
                    )
                }
                ("organizations", "name")
                    if !input.id_value.is_empty()
                        && input.id_value == input.id_value.trim()
                        && input.id_value.chars().count() <= 255
                        && !input.fields.contains_key("name") =>
                {
                    ("name", to_raw_value(&input.id_value))
                }
                _ => return Err("Invalid Pipedrive upsert identity or required name"),
            };
        let identity = identity.map_err(|_| "Could not encode the Pipedrive identity field")?;
        let create_body = encode_write_body(
            &input.fields,
            &input.custom_fields,
            Some((identity_key, &identity)),
        )?;
        let update_body = if input.fields.is_empty() && input.custom_fields.is_empty() {
            None
        } else {
            Some(encode_write_body(
                &input.fields,
                &input.custom_fields,
                None,
            )?)
        };
        let mut query = url::form_urlencoded::Serializer::new(String::new());
        query
            .append_pair("term", &input.id_value)
            .append_pair("fields", &input.id_property)
            .append_pair("exact_match", "true")
            .append_pair("limit", "50");
        let search_path = format!("/api/v2/{}/search?{}", input.object_type, query.finish());
        let identity_matcher = Regex::new(&format!(r"(?i)\A{}\z", regex::escape(&input.id_value)))
            .map_err(|_| "Invalid Pipedrive identity matcher")?;
        Ok(Self {
            search_path,
            identity_matcher,
            create_body,
            update_body,
        })
    }
}

fn valid_plain_email(value: &str) -> bool {
    if value.len() > 254 {
        return false;
    }
    let Some((local, domain)) = value.split_once('@') else {
        return false;
    };
    dot_atom(local)
        && if let Some(address) = domain
            .strip_prefix('[')
            .and_then(|rest| rest.strip_suffix(']'))
        {
            address.parse::<IpAddr>().is_ok()
        } else {
            dot_atom(domain)
        }
}

fn dot_atom(text: &str) -> bool {
    !text.is_empty()
        && !text.starts_with('.')
        && !text.ends_with('.')
        && !text.contains("..")
        && text
            .chars()
            .all(|c| !c.is_ascii() || (c.is_ascii_graphic() && !r#"()<>[]:;@\,""#.contains(c)))
}

fn record_from_exchange(exchange: &Exchange, object_type: &str) -> Option<CRMObject> {
    envelope(&exchange.body).and_then(|(data, _)| record(data, object_type, false))
}

fn malformed() -> Rejection {
    Rejection::branch(
        "invalidResponse",
        FailureKind::Protocol,
        "Pipedrive returned invalid record data",
    )
}

fn completed(
    object: CRMObject,
    created: bool,
    receipt: Receipt,
) -> MutationAttempt<UpsertedObject> {
    MutationAttempt::branch(
        "upserted",
        UpsertedObject {
            object,
            created,
            matching_ids: Vec::new(),
        },
        receipt,
        None,
    )
}

fn defect(kind: FailureKind, message: &str) -> MutationAttempt<UpsertedObject> {
    mutation_attempt(
        Rejection::branch("defect", kind, message),
        OPERATION,
        Receipt::default(),
    )
}

fn uncertain(
    kind: FailureKind,
    message: impl Into<String>,
    receipt: Receipt,
) -> MutationAttempt<UpsertedObject> {
    MutationAttempt::uncertain(UpsertedObject::default(), failure(kind, message), receipt)
}

fn failure(kind: FailureKind, message: impl Into<String>) -> Failure {
    Failure::new(kind, "pipedrive", OPERATION, message)
}

fn checkpoint_retry() -> MutationAttempt<UpsertedObject> {
    retry(
        OPERATION,
        FailureKind::Availability,
        "The dispatch checkpoint could not authorize a send or retry",
        0.0,
    )
}
