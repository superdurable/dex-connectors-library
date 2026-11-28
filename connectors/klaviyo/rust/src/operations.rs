// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, CreateEventInput, EventAcceptance, GetProfileInput, ListProfilesInput, Profile,
    ProfilesPage, generated_definitions as definitions, profiles,
};
use dex_connectors_sdk::{
    self as sdk, Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, ValidationError,
};
use sdk::providerhttp::{ProviderHttpError, ProviderHttpResponse};
use sha2::{Digest, Sha256};
use std::{sync::Arc, time::SystemTime};

/// Read a profile using its opaque ID.
pub struct GetProfileOperation(pub(crate) Arc<Client>);
/// Read a bounded page with optional cursor and exact email filter.
pub struct ListProfilesOperation(pub(crate) Arc<Client>);
/// Submit an event with the SHA-256 digest of the stable call ID as its unique_id.
pub struct CreateEventOperation(pub(crate) Arc<Client>);

impl Query for GetProfileOperation {
    type Input = GetProfileInput;
    type Output = Profile;
    fn definition(&self) -> QueryDefinition {
        definitions::GetProfile::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &GetProfileInput) -> QueryAttempt<Profile> {
        self.0.read(
            call,
            "getProfile",
            profiles::profile_path(&input.id),
            "found",
            profiles::decode_profile,
        )
    }
}

impl Query for ListProfilesOperation {
    type Input = ListProfilesInput;
    type Output = ProfilesPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListProfiles::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &ListProfilesInput) -> QueryAttempt<ProfilesPage> {
        self.0.read(
            call,
            "listProfiles",
            profiles::list_path(input),
            "listed",
            profiles::decode_page,
        )
    }
}

impl Client {
    fn read<T: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: Option<String>,
        success: &str,
        decode: fn(&[u8]) -> Option<T>,
    ) -> QueryAttempt<T> {
        let branch = |name, kind, message| {
            QueryAttempt::branch(
                name,
                T::default(),
                Receipt::default(),
                Some(Failure::new(kind, "klaviyo", operation, message)),
            )
        };
        let retry = |kind, message, delay| {
            QueryAttempt::retry(Failure::new(kind, "klaviyo", operation, message), delay)
        };
        let Some(path) = path else {
            return branch("defect", FailureKind::Validation, "Invalid profile query");
        };
        let mut response = match self.send(call, "GET", &path, Vec::new()) {
            Ok(r) => r,
            Err(FailureKind::Authentication) => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Klaviyo credentials",
                );
            }
            Err(FailureKind::Availability) if operation == "listProfiles" => {
                return branch(
                    "defect",
                    FailureKind::Availability,
                    "Profile list credentials unavailable",
                );
            }
            Err(kind) => return retry(kind, "Profile query unavailable", 0.0),
        };
        let status = response.status();
        if retry_status(status) {
            return retry(
                FailureKind::Availability,
                "Klaviyo temporarily unavailable",
                retry_delay(&response),
            );
        }
        if operation == "getProfile" && status == 404 {
            return branch("notFound", FailureKind::NotFound, "Profile not found");
        }
        if status != 200 {
            return branch(
                "providerRejected",
                rejection_kind(status),
                "Klaviyo rejected profile request",
            );
        }
        let body =
            match sdk::providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
                Ok(b) => b,
                Err(ProviderHttpError::BodyTooLarge(_)) => {
                    return branch(
                        "invalidResponse",
                        FailureKind::ResponseTooLarge,
                        "Profile response too large",
                    );
                }
                Err(_) => {
                    return retry(
                        if operation == "getProfile" {
                            FailureKind::Availability
                        } else {
                            FailureKind::Transport
                        },
                        "Profile response interrupted",
                        0.0,
                    );
                }
            };
        match decode(&body) {
            Some(value) => QueryAttempt::branch(success, value, Receipt::default(), None),
            None => branch(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Klaviyo profile response",
            ),
        }
    }
}

impl Mutation for CreateEventOperation {
    type Input = CreateEventInput;
    type Output = EventAcceptance;
    fn definition(&self) -> MutationDefinition {
        definitions::CreateEvent::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &CreateEventInput) -> IdempotencyKey {
        IdempotencyKey::new(format!("{:x}", Sha256::digest(call_id.as_str().as_bytes())))
    }
    fn invoke(
        &self,
        call: &Call<'_>,
        input: &CreateEventInput,
    ) -> MutationAttempt<EventAcceptance> {
        let failure = |kind, msg| Failure::new(kind, "klaviyo", "createEvent", msg);
        let branch = |name, kind, msg| {
            MutationAttempt::branch(
                name,
                EventAcceptance::default(),
                Receipt::default(),
                Some(failure(kind, msg)),
            )
        };
        if !profiles::valid_email(&input.email)
            || input.metric_name.trim().is_empty()
            || call.idempotency_key.as_str().is_empty()
        {
            return branch(
                "defect",
                FailureKind::Validation,
                "Email, metric name and call identity are required",
            );
        }
        let event = serde_json::json!({"data":{"type":"event","attributes":{
            "properties":input.properties, "metric":{"data":{"type":"metric","attributes":{"name":input.metric_name}}},
            "profile":{"data":{"type":"profile","attributes":{"email":input.email}}}, "unique_id":call.idempotency_key.as_str()
        }}});
        let payload = match sdk::go_json::to_go_json_vec(&event) {
            Ok(bytes) if bytes.len() <= 1 << 20 => bytes,
            _ => {
                return branch(
                    "defect",
                    FailureKind::Validation,
                    "Event payload is too large",
                );
            }
        };
        let response = match self.0.send(call, "POST", "/events", payload) {
            Ok(r) => r,
            Err(FailureKind::Authentication) => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Klaviyo credentials",
                );
            }
            Err(kind) => {
                return MutationAttempt::retry(failure(kind, "Event submission unavailable"), 0.0);
            }
        };
        let status = response.status();
        if retry_status(status) {
            return MutationAttempt::retry(
                failure(FailureKind::Availability, "Klaviyo temporarily unavailable"),
                retry_delay(&response),
            );
        }
        match status {
            202 => MutationAttempt::branch(
                "accepted",
                EventAcceptance { accepted: true },
                Receipt::default(),
                None,
            ),
            400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422 => branch(
                "providerRejected",
                rejection_kind(status),
                "Klaviyo rejected the event",
            ),
            _ => MutationAttempt::retry(
                failure(FailureKind::Availability, "Klaviyo event outcome unknown"),
                0.0,
            ),
        }
    }
}

fn retry_status(status: u16) -> bool {
    matches!(status, 408 | 409 | 429 | 500..)
}
fn rejection_kind(status: u16) -> FailureKind {
    match status {
        401 => FailureKind::Authentication,
        403 => FailureKind::Authorization,
        _ => FailureKind::ProviderRejection,
    }
}
fn retry_delay(response: &ProviderHttpResponse) -> f64 {
    sdk::providerhttp::parse_retry_after(
        response.headers().get("Retry-After").unwrap_or(""),
        SystemTime::now(),
    )
}

/// Bind the GetProfile Query to a Klaviyo connection and validate its branch targets.
pub fn new_get_profile_step<Input>(
    config: QueryStepConfig<Input, GetProfileOperation>,
) -> Result<QueryStep<Input, GetProfileOperation>, ValidationError> {
    if config.connection.provider != "klaviyo" {
        return Err(ValidationError::new("Klaviyo connection provider differs"));
    }
    QueryStep::new(config)
}

/// Bind the ListProfiles Query to a Klaviyo connection and validate its branch targets.
pub fn new_list_profiles_step<Input>(
    config: QueryStepConfig<Input, ListProfilesOperation>,
) -> Result<QueryStep<Input, ListProfilesOperation>, ValidationError> {
    if config.connection.provider != "klaviyo" {
        return Err(ValidationError::new("Klaviyo connection provider differs"));
    }
    QueryStep::new(config)
}

/// Bind the CreateEvent Mutation to a Klaviyo connection and validate its branch targets.
pub fn new_create_event_step<Input>(
    config: MutationStepConfig<Input, CreateEventOperation>,
) -> Result<MutationStep<Input, CreateEventOperation>, ValidationError> {
    if config.connection.provider != "klaviyo" {
        return Err(ValidationError::new("Klaviyo connection provider differs"));
    }
    MutationStep::new(config)
}
