// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, QueryWaybillTraceInput, WaybillTrace, generated_definitions, printable,
    response::{self, Outcome},
};
use dex_connectors_sdk::{
    self as sdk, Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep,
    QueryStepConfig, Receipt, ValidationError,
};
use sdk::providerhttp;
use std::{sync::Arc, time::SystemTime};

/// Read the tracking history for an authorized JDLogistics waybill.
pub struct QueryWaybillTraceOperation(pub(crate) Arc<Client>);
impl Query for QueryWaybillTraceOperation {
    type Input = QueryWaybillTraceInput;
    type Output = WaybillTrace;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryWaybillTrace::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<WaybillTrace> {
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                WaybillTrace::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "jdlogistics",
                    "queryWaybillTrace",
                    message,
                )),
            )
        };
        let retry = |kind, message, delay| {
            QueryAttempt::retry(
                Failure::new(kind, "jdlogistics", "queryWaybillTrace", message),
                delay,
            )
        };
        if !(printable(&input.waybill_no, 100)) {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid waybill identifier",
            );
        }
        let mut response = match self.0.send(call, input) {
            Ok(r) => r,
            Err(FailureKind::Authentication) => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Tracking credentials unavailable",
                );
            }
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
            Err(_) => return retry(FailureKind::Transport, "Tracking response interrupted", 0.0),
        };
        if status != 200 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Provider rejected the waybill query",
            );
        }
        match response::decode(&body, input) {
            Some(Outcome::Found(trace)) => {
                QueryAttempt::branch("found", trace, Receipt::default(), None)
            }
            Some(Outcome::Rejected) => failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Provider rejected the waybill query",
            ),
            Some(Outcome::Unavailable) => retry(
                FailureKind::Availability,
                "Tracking service temporarily unavailable",
                0.0,
            ),
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid tracking response",
            ),
        }
    }
}
/// Bind the tracking query to the named JDLogistics connection and its branch targets.
pub fn new_query_waybill_trace_step<Input>(
    config: QueryStepConfig<Input, QueryWaybillTraceOperation>,
) -> Result<QueryStep<Input, QueryWaybillTraceOperation>, ValidationError> {
    if config.connection.provider != "jdlogistics" {
        return Err(ValidationError::new("Waybill connection provider differs"));
    }
    QueryStep::new(config)
}
