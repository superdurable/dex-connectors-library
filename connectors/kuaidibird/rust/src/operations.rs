// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, QueryTrackingInput, QueryTrackingOutput, generated_definitions,
    response::{self, Outcome},
};
use dex_connectors_sdk::{
    self as sdk, Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep,
    QueryStepConfig, Receipt, ValidationError,
};
use sdk::providerhttp;
use std::sync::Arc;
use std::time::SystemTime;

/// Read the tracking history for an authorized KuaidiBird waybill.
pub struct QueryTrackingOperation(pub(crate) Arc<Client>);
impl Query for QueryTrackingOperation {
    type Input = QueryTrackingInput;
    type Output = QueryTrackingOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryTracking::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<QueryTrackingOutput> {
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                QueryTrackingOutput::default(),
                Receipt::default(),
                Some(Failure::new(kind, "kuaidibird", "queryTracking", message)),
            )
        };
        let retry = |kind, message, delay| {
            QueryAttempt::retry(
                Failure::new(kind, "kuaidibird", "queryTracking", message),
                delay,
            )
        };
        if !input.is_valid() {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid carrier or tracking input",
            );
        }
        let account = match self.0.account(call) {
            Ok(account) => account,
            Err(kind) => return failed("defect", kind, "Tracking credentials unavailable"),
        };
        let mut response = match self.0.send(&account, input) {
            Ok(response) => response,
            Err(kind) => return retry(kind, "Tracking request failed", 0.0),
        };
        let status = response.status();
        if status == 429 || status == 408 || status >= 500 {
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "Tracking service temporarily unavailable",
                delay,
            );
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Tracking response exceeded limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Tracking response interrupted",
                    0.0,
                );
            }
        };
        match response::decode(&body, input, account.business_id.reveal(), status) {
            Some(Outcome::Retrieved(trace)) => {
                QueryAttempt::branch("retrieved", trace, Receipt::default(), None)
            }
            Some(Outcome::Rejected(kind)) => {
                failed("providerRejected", kind, "Provider rejected tracking query")
            }
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid tracking response",
            ),
        }
    }
}
/// Bind the tracking query to the named KuaidiBird connection and its branch targets.
pub fn new_query_tracking_step<Input>(
    config: QueryStepConfig<Input, QueryTrackingOperation>,
) -> Result<QueryStep<Input, QueryTrackingOperation>, ValidationError> {
    if config.connection.provider != "kuaidibird" {
        return Err(ValidationError::new("Waybill connection provider differs"));
    }
    QueryStep::new(config)
}
