// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::Client;
use crate::client::{BodyError, ReadError};
use dex_connectors_sdk::singledispatch::{DecisionKind, Fence};
use dex_connectors_sdk::{Call, Failure, FailureKind, MutationAttempt, Receipt};
use serde_json::Value;
use std::time::Duration;

pub(crate) struct LimitedWrite<'a> {
    pub(crate) operation: &'static str,
    pub(crate) success_branch: &'static str,
    pub(crate) not_found_branch: &'static str,
    pub(crate) timeout: Duration,
    pub(crate) path: &'a str,
    pub(crate) body: &'a [u8],
    pub(crate) object_id: &'a str,
}

impl LimitedWrite<'_> {
    pub(crate) fn execute<Output>(
        &self,
        client: &Client,
        call: &Call<'_>,
        echo: Output,
        decode: impl FnOnce(&Value) -> Option<(Output, &str)>,
    ) -> MutationAttempt<Output> {
        let failure = |kind, message| Failure::new(kind, "trello", self.operation, message);
        let checkpoint_retry = |delay| {
            MutationAttempt::retry(
                failure(
                    FailureKind::Availability,
                    "Trello dispatch checkpoint is unavailable",
                ),
                delay,
            )
        };
        let receipt = Receipt {
            provider_object_id: self.object_id.into(),
            ..Receipt::default()
        };
        let Ok(fence) = Fence::new(call, self.timeout, call.max_sends()) else {
            return MutationAttempt::branch(
                "defect",
                echo,
                Receipt::default(),
                Some(failure(
                    FailureKind::LocalDefect,
                    "Trello dispatch checkpoint could not start",
                )),
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return checkpoint_retry(0.0);
        }
        if decision.kind == DecisionKind::ReadBackRequired
            || decision
                .marker
                .as_ref()
                .is_some_and(|marker| !marker.provider_id.is_empty())
        {
            return MutationAttempt::uncertain(
                echo,
                failure(
                    FailureKind::Transport,
                    "An earlier Trello write may have taken effect",
                ),
                receipt,
            );
        }
        let has_prior_send = decision.prior_send_upper_bound > 0;
        let credentials = match client.resolve(call) {
            Ok(credentials) => credentials,
            Err(error) => {
                if !has_prior_send && fence.record_not_sent().is_err() {
                    return checkpoint_retry(0.0);
                }
                return match error {
                    ReadError::Retry(kind, message, delay) => {
                        MutationAttempt::retry(failure(kind, message), delay)
                    }
                    ReadError::Branch(_, kind, message) if has_prior_send => {
                        MutationAttempt::uncertain(echo, failure(kind, message), Receipt::default())
                    }
                    ReadError::Branch(branch, kind, message) => MutationAttempt::branch(
                        branch,
                        echo,
                        Receipt::default(),
                        Some(failure(kind, message)),
                    ),
                };
            }
        };
        let exchange = match fence.dispatch(|deadline| {
            client.exchange(
                "POST",
                self.path,
                &credentials,
                Some(self.body),
                Some(deadline),
            )
        }) {
            Ok(result) => result,
            Err(_) => return checkpoint_retry(0.0),
        };
        let unknown = |echo, kind, message, receipt| {
            if decision.prior_send_upper_bound + 1 < call.max_sends() {
                MutationAttempt::retry(failure(kind, message), 0.0)
            } else {
                MutationAttempt::uncertain(echo, failure(kind, message), receipt)
            }
        };
        let retry_without_send = |kind, message, delay| {
            if fence.record_can_resend().is_err() {
                return checkpoint_retry(delay);
            }
            MutationAttempt::retry(failure(kind, message), delay)
        };
        let exchange = match exchange {
            Ok(exchange) => exchange,
            Err(error) if error.is_provably_not_sent() => {
                return retry_without_send(FailureKind::Transport, "Trello was not reached", 0.0);
            }
            Err(_) => {
                return unknown(
                    echo,
                    FailureKind::Transport,
                    "Trello write outcome is unknown",
                    receipt,
                );
            }
        };
        let status = exchange.status;
        let receipt = exchange.receipt(self.object_id);
        if (200..=299).contains(&status) {
            let problem = match &exchange.document {
                Ok(document) => {
                    if let Some((output, id)) = document.as_ref().and_then(decode) {
                        // An accepted response confirms the write even if the checkpoint fails.
                        let _ = fence.record_provider_id(id);
                        return MutationAttempt::branch(
                            self.success_branch,
                            output,
                            exchange.receipt(id),
                            None,
                        );
                    }
                    FailureKind::Protocol
                }
                Err(BodyError::TooLarge) => FailureKind::ResponseTooLarge,
                Err(BodyError::Interrupted) => FailureKind::Transport,
                Err(BodyError::ReflectedCredential) => FailureKind::Protocol,
            };
            return MutationAttempt::uncertain(
                echo,
                failure(
                    problem,
                    "Trello accepted the write without a usable reference",
                ),
                receipt,
            );
        }
        match status {
            429 => {
                return retry_without_send(
                    FailureKind::RateLimit,
                    "Trello rate limited the write",
                    if exchange.delay > 0.0 {
                        exchange.delay
                    } else {
                        10.0
                    },
                );
            }
            503 => {
                return retry_without_send(
                    FailureKind::Availability,
                    "Trello is temporarily unavailable",
                    exchange.delay,
                );
            }
            _ => {}
        }
        if matches!(
            exchange.document,
            Err(BodyError::TooLarge | BodyError::Interrupted)
        ) {
            return unknown(
                echo,
                FailureKind::Transport,
                "Trello refusal was incomplete",
                receipt,
            );
        }
        let kind = match status {
            400 => FailureKind::Validation,
            401 => FailureKind::Authentication,
            403 => FailureKind::Authorization,
            404 => FailureKind::NotFound,
            411 | 413..=415 | 422 => FailureKind::ProviderRejection,
            409 => {
                return unknown(
                    echo,
                    FailureKind::Conflict,
                    "Trello write conflicted",
                    receipt,
                );
            }
            _ => {
                return unknown(
                    echo,
                    FailureKind::Availability,
                    "Trello write outcome is unknown",
                    receipt,
                );
            }
        };
        let refusal = failure(kind, "Trello rejected the write");
        if has_prior_send {
            return MutationAttempt::uncertain(echo, refusal, receipt);
        }
        if fence.record_can_resend().is_err() {
            return checkpoint_retry(0.0);
        }
        let branch = if status == 404 {
            self.not_found_branch
        } else {
            "providerRejected"
        };
        MutationAttempt::branch(branch, echo, receipt, Some(refusal))
    }
}
