// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions as definitions, mailbox_pages, models::*};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};
/// Read one sending domain’s delivery events.
pub struct GetEventsOperation(pub(crate) Arc<Client>);
impl Query for GetEventsOperation {
    type Input = GetEventsInput;
    type Output = EventsOutput;
    fn definition(&self) -> QueryDefinition {
        definitions::GetEvents::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getEvents",
            mailbox_pages::events_path(input),
            mailbox_pages::events,
        )
    }
}
/// Bind the GetEvents query to its named Mailgun connection.
pub fn new_get_events_step<I>(
    config: QueryStepConfig<I, GetEventsOperation>,
) -> Result<QueryStep<I, GetEventsOperation>, ValidationError> {
    if config.connection.provider != "mailgun" {
        return Err(ValidationError::new("Mailgun provider differs"));
    }
    QueryStep::new(config)
}
/// List a page of sending domains.
pub struct ListDomainsOperation(pub(crate) Arc<Client>);
impl Query for ListDomainsOperation {
    type Input = ListDomainsInput;
    type Output = DomainsOutput;
    fn definition(&self) -> QueryDefinition {
        definitions::ListDomains::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listDomains",
            mailbox_pages::domains_path(input),
            mailbox_pages::domains,
        )
    }
}
/// Bind the ListDomains query to its named Mailgun connection.
pub fn new_list_domains_step<I>(
    config: QueryStepConfig<I, ListDomainsOperation>,
) -> Result<QueryStep<I, ListDomainsOperation>, ValidationError> {
    if config.connection.provider != "mailgun" {
        return Err(ValidationError::new("Mailgun provider differs"));
    }
    QueryStep::new(config)
}
impl Client {
    fn read<T: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: Option<String>,
        decode: impl FnOnce(&[u8]) -> Option<T>,
    ) -> QueryAttempt<T> {
        let branch = |name, kind, message| {
            QueryAttempt::branch(
                name,
                T::default(),
                Receipt::default(),
                Some(Failure::new(kind, "mailgun", operation, message)),
            )
        };
        let retry = |kind, message, delay| {
            QueryAttempt::retry(Failure::new(kind, "mailgun", operation, message), delay)
        };
        let Some(path) = path else {
            return branch("defect", FailureKind::Validation, "Invalid Mailgun filters");
        };
        let mut response = match self.send(call, "GET", &path) {
            Ok(response) => response,
            Err(FailureKind::Authentication) => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "connection credentials are unavailable",
                );
            }
            Err(_) => return retry(FailureKind::Availability, "provider request failed", 0.0),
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
                if status == 429 {
                    "provider rate limit"
                } else {
                    "provider temporarily unavailable"
                },
                delay,
            );
        }
        if status != 200 {
            return branch(
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("provider rejected HTTP {status}"),
            );
        }
        match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => match decode(&body) {
                Some(output) => QueryAttempt::branch("listed", output, Receipt::default(), None),
                None => branch(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "provider returned unusable JSON",
                ),
            },
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "provider response exceeded configured limit",
            ),
            Err(_) => retry(
                FailureKind::Availability,
                "provider response was interrupted",
                0.0,
            ),
        }
    }
}
