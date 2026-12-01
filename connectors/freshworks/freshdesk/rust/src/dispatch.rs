// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::client::{Reply, RequestError};
use crate::{Client, Credentials};
use dex_connectors_sdk::singledispatch::{DecisionKind, Fence};
use dex_connectors_sdk::{Call, Failure, FailureKind, MutationAttempt, Receipt};
use std::time::{Duration, Instant};

pub(crate) struct LimitedWrite<'a> {
    pub(crate) operation: &'static str,
    pub(crate) branch: &'static str,
    pub(crate) can_return_not_found: bool,
    pub(crate) timeout: Duration,
    pub(crate) path: &'a str,
    pub(crate) body: &'a [u8],
}

pub(crate) type ReadBackError = Box<(RequestError, Receipt)>;
pub(crate) type ReadBack<Output> = Result<(Output, Receipt), ReadBackError>;

impl LimitedWrite<'_> {
    pub(crate) fn execute<Output: Default>(
        &self,
        client: &Client,
        call: &Call<'_>,
        decode: impl FnOnce(&[u8]) -> Option<(Output, i64)>,
        read_back: impl FnOnce(&Credentials, i64, Instant) -> ReadBack<Output>,
    ) -> MutationAttempt<Output> {
        let Ok(fence) = Fence::new(call, self.timeout, call.max_sends()) else {
            return self.failed(
                "defect",
                FailureKind::LocalDefect,
                "Freshdesk dispatch checkpoint could not start",
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return self.checkpoint_retry();
        }
        let saved = decision
            .marker
            .as_ref()
            .map(|marker| marker.provider_id.as_str())
            .filter(|id| !id.is_empty());
        let saved_id = saved
            .and_then(|id| id.parse::<i64>().ok())
            .filter(|id| *id > 0);
        if saved.is_some() && saved_id.is_none() {
            return self.uncertain(
                invalid_response("Saved Freshdesk record ID is invalid"),
                Receipt::default(),
            );
        }
        if decision.kind == DecisionKind::ReadBackRequired && saved_id.is_none() {
            return self.uncertain(
                RequestError::Retry(
                    FailureKind::Transport,
                    "Prior Freshdesk writes could not be confirmed at the send cap",
                    0.0,
                ),
                Receipt::default(),
            );
        }
        let first_send = saved_id.is_none() && decision.prior_send_upper_bound == 0;
        let deadline = Instant::now() + self.timeout.saturating_sub(Duration::from_secs(1));
        let key = match client.resolve(call) {
            Ok(key) => key,
            Err(error) => {
                if first_send && fence.record_not_sent().is_err() {
                    return self.checkpoint_retry();
                }
                return match error {
                    RequestError::Branch(branch, ..) if first_send => MutationAttempt::branch(
                        branch,
                        Output::default(),
                        Receipt::default(),
                        Some(error.failure(self.operation)),
                    ),
                    RequestError::Branch(..) => self.uncertain(error, Receipt::default()),
                    _ => self.retry(error),
                };
            }
        };
        if let Some(id) = saved_id {
            return self.confirm(read_back(&key, id, deadline), true);
        }
        let exchange = match fence.dispatch(|write_deadline| {
            client.exchange(
                "POST",
                self.path,
                &[],
                Some(self.body),
                &key,
                deadline.min(write_deadline),
            )
        }) {
            Ok(exchange) => exchange,
            Err(_) => return self.checkpoint_retry(),
        };
        let id = accepted_id(&exchange.reply.body);
        if exchange.accepted()
            && exchange.error.is_none()
            && let Some((output, provider_id)) = decode(&exchange.reply.body)
        {
            // A valid response confirms the write even if the optional checkpoint fails.
            let _ = fence.record_provider_id(&provider_id.to_string());
            return MutationAttempt::branch(
                self.branch,
                output,
                exchange.reply.receipt(Some(provider_id)),
                None,
            );
        }
        if let Some(id) = id {
            let recorded = fence.record_provider_id(&id.to_string()).is_ok();
            return self.confirm(read_back(&key, id, deadline), recorded);
        }
        let error = exchange.error.unwrap_or_else(|| {
            invalid_response("Freshdesk accepted the write without a usable record ID")
        });
        let receipt = exchange.reply.receipt(None);
        if exchange.accepted() {
            return self.uncertain(error, receipt);
        }
        if exchange.may_retry_without_send() {
            // If the checkpoint fails, the prior claim still counts toward the cap.
            let _ = fence.record_can_resend();
            return self.retry(error);
        }
        if exchange.definitely_refused() {
            if !first_send {
                return self.uncertain(error, receipt);
            }
            if fence.record_can_resend().is_err() {
                return self.checkpoint_retry();
            }
            let branch = if self.can_return_not_found && exchange.status == 404 {
                "notFound"
            } else {
                "providerRejected"
            };
            return MutationAttempt::branch(
                branch,
                Output::default(),
                receipt,
                Some(error.failure(self.operation)),
            );
        }
        if decision.prior_send_upper_bound + 1 < call.max_sends() {
            self.retry(error)
        } else {
            self.uncertain(error, receipt)
        }
    }

    fn confirm<Output: Default>(
        &self,
        read_back: ReadBack<Output>,
        saved: bool,
    ) -> MutationAttempt<Output> {
        match read_back {
            Ok((output, receipt)) => MutationAttempt::branch(self.branch, output, receipt, None),
            Err(problem) => {
                let (error, receipt) = *problem;
                if saved && !matches!(error, RequestError::Branch(..)) {
                    self.retry(error)
                } else {
                    self.uncertain(error, receipt)
                }
            }
        }
    }

    fn failed<Output: Default>(
        &self,
        branch: &'static str,
        kind: FailureKind,
        message: &'static str,
    ) -> MutationAttempt<Output> {
        MutationAttempt::branch(
            branch,
            Output::default(),
            Receipt::default(),
            Some(Failure::new(kind, "freshdesk", self.operation, message)),
        )
    }

    fn uncertain<Output: Default>(
        &self,
        error: RequestError,
        receipt: Receipt,
    ) -> MutationAttempt<Output> {
        MutationAttempt::uncertain(Output::default(), error.failure(self.operation), receipt)
    }

    fn retry<Output>(&self, error: RequestError) -> MutationAttempt<Output> {
        MutationAttempt::retry(error.failure(self.operation), error.delay())
    }

    fn checkpoint_retry<Output>(&self) -> MutationAttempt<Output> {
        self.retry(RequestError::Retry(
            FailureKind::Availability,
            "Freshdesk dispatch checkpoint is unavailable",
            0.0,
        ))
    }
}

pub(crate) fn read_back_error(reply: &Reply, id: i64, error: RequestError) -> ReadBackError {
    Box::new((error, reply.receipt(Some(id))))
}

pub(crate) fn invalid_response(message: &'static str) -> RequestError {
    RequestError::Branch("invalidResponse", FailureKind::Protocol, message)
}

pub(crate) fn accepted_id(body: &[u8]) -> Option<i64> {
    serde_json::from_slice::<serde_json::Value>(body)
        .ok()?
        .get("id")?
        .as_i64()
        .filter(|&id| id > 0)
}

pub(crate) fn escape_html(text: &str) -> String {
    text.replace("\r\n", "\n")
        .replace('&', "&amp;")
        .replace('<', "&lt;")
        .replace('>', "&gt;")
        .replace('"', "&#34;")
        .replace('\'', "&#39;")
        .replace('\n', "<br>")
}
