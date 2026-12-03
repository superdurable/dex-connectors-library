// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Credentials,
    reads::is_login,
    repository_page::AccountRecord,
    transport::{ID, RequestFailure, Response},
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, MutationAttempt, Receipt,
    singledispatch::{DecisionKind, Fence, FenceError},
};
use sha2::{Digest, Sha256};
use std::time::{Duration, Instant};

pub(crate) trait Creation {
    type Record;
    type Output;

    fn operation(&self) -> &'static str;
    fn path(&self) -> &str;
    fn requested(self) -> Self::Output;
    fn record(&self, body: &[u8]) -> Option<Self::Record>;
    fn provider_id(record: &Self::Record) -> String;
    fn confirmed(self, record: Self::Record, receipt: &mut Receipt) -> Self::Output;
    fn read_back(
        &self,
        connection: &ReadBackConnection<'_, '_>,
        saved: &str,
    ) -> Result<ReadBack<Self::Record>, ReadBackFailure>;
}

pub(crate) enum ReadBack<T> {
    Found(T, Receipt),
    Missing(Receipt),
}

pub(crate) enum ReadBackFailure {
    Unverifiable(Box<Receipt>),
    Retry(RequestFailure),
}

impl ReadBackFailure {
    pub(crate) fn unverifiable(receipt: Receipt) -> Self {
        Self::Unverifiable(Box::new(receipt))
    }
}

pub(crate) fn create<C: Creation>(
    client: &Client,
    call: &Call<'_>,
    operation: C,
    payload: &[u8],
    timeout: Duration,
) -> MutationAttempt<C::Output> {
    let operation_id = operation.operation();
    let Ok(fence) = Fence::new(call, timeout, call.max_sends()) else {
        return local_error(operation, false);
    };
    let decision = fence.decide();
    if decision.kind == DecisionKind::FailClosed {
        return retry(operation_id, FailureKind::Availability, 0.0);
    }
    let has_possible_send =
        decision.kind != DecisionKind::SendAllowed || decision.prior_send_upper_bound > 0;
    let credentials = match client
        .resolve_for_mutation(call)
        .and_then(repository_credentials)
    {
        Ok(credentials) => credentials,
        Err(failure) if failure.branch.is_none() => {
            if !has_possible_send && fence.record_not_sent().is_err() {
                return retry(operation_id, FailureKind::Availability, 0.0);
            }
            return failure.mutation(operation_id, operation.requested());
        }
        Err(failure) if has_possible_send => {
            return uncertain(operation, failure.kind, *failure.receipt);
        }
        Err(failure) => {
            // The branch ends the Step even when storing the not-sent marker fails.
            let _checkpoint = fence.record_not_sent();
            return failure.mutation(operation_id, operation.requested());
        }
    };
    let connection = ReadBackConnection {
        client,
        call,
        credentials: &credentials,
    };
    if has_possible_send {
        let saved = decision
            .marker
            .as_ref()
            .filter(|marker| marker.call_id == call.id)
            .map_or("", |marker| marker.provider_id.as_str());
        match operation.read_back(&connection, saved) {
            Ok(ReadBack::Found(record, receipt)) => {
                return complete(operation, record, receipt, true);
            }
            Err(ReadBackFailure::Retry(failure)) => {
                return failure.mutation(operation_id, operation.requested());
            }
            Err(ReadBackFailure::Unverifiable(receipt)) => {
                return uncertain(operation, FailureKind::Availability, *receipt);
            }
            Ok(ReadBack::Missing(receipt))
                if decision.kind == DecisionKind::ReadBackRequired || !saved.is_empty() =>
            {
                return uncertain(operation, FailureKind::Availability, receipt);
            }
            Ok(ReadBack::Missing(_)) => {}
        }
    }
    dispatch(
        operation,
        &connection,
        &fence,
        payload,
        decision.prior_send_upper_bound + 1,
        has_possible_send,
    )
}

fn dispatch<C: Creation>(
    operation: C,
    connection: &ReadBackConnection<'_, '_>,
    fence: &Fence<'_>,
    payload: &[u8],
    send_count: u32,
    has_possible_send: bool,
) -> MutationAttempt<C::Output> {
    let operation_id = operation.operation();
    let sender = CreationSend {
        client: connection.client,
        credentials: connection.credentials,
        path: operation.path(),
        payload,
    };
    let within_cap = send_count < connection.call.max_sends();
    let (response, usable) = match fence.dispatch(|deadline| sender.send(deadline)) {
        Ok(Ok(answer)) => answer,
        Ok(Err(error)) if error.is_provably_not_sent() => {
            return unprocessed(fence, operation_id, FailureKind::Transport, 0.0);
        }
        Ok(Err(_)) => {
            return reconcile(
                operation,
                connection,
                FailureKind::Transport,
                within_cap,
                Receipt::default(),
            );
        }
        Err(FenceError::Checkpoint(_) | FenceError::InsufficientAttemptTime { .. }) => {
            return retry(operation_id, FailureKind::Availability, 0.0);
        }
        Err(FenceError::DispatchNotAllowed) => return local_error(operation, has_possible_send),
    };
    let status = response.status;
    let receipt = response.receipt();
    if (200..300).contains(&status) {
        if let Some(record) = usable.then(|| operation.record(&response.body)).flatten() {
            // A failed ID checkpoint still leaves the claimed send for read-back.
            let _checkpoint = fence.record_provider_id(&C::provider_id(&record));
            return complete(operation, record, receipt, false);
        }
        if let Ok(ReadBack::Found(record, read_receipt)) = operation.read_back(connection, "") {
            return complete(operation, record, read_receipt, true);
        }
        return uncertain(operation, FailureKind::Protocol, receipt);
    }
    let terminal = connection
        .client
        .classify(&response, receipt.clone())
        .expect_err("failure status");
    if terminal.kind == FailureKind::RateLimit || status == 503 {
        return unprocessed(fence, operation_id, terminal.kind, terminal.delay);
    }
    if !usable && status >= 400 {
        return reconcile(
            operation,
            connection,
            FailureKind::Availability,
            within_cap,
            receipt,
        );
    }
    if status == 401
        && connection
            .client
            .replacement_credential(connection.call, connection.credentials)
            .is_some()
    {
        return unprocessed(fence, operation_id, FailureKind::Authentication, 0.0);
    }
    if matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422) {
        let refusal = terminal.after_absolute_write_status(status);
        if send_count > 1 {
            return uncertain(operation, refusal.kind, receipt);
        }
        if fence.record_can_resend().is_err() {
            return retry(operation_id, FailureKind::Availability, 0.0);
        }
        return refusal.mutation(operation_id, operation.requested());
    }
    reconcile(
        operation,
        connection,
        FailureKind::Availability,
        within_cap,
        receipt,
    )
}

fn reconcile<C: Creation>(
    operation: C,
    connection: &ReadBackConnection<'_, '_>,
    kind: FailureKind,
    within_cap: bool,
    receipt: Receipt,
) -> MutationAttempt<C::Output> {
    match operation.read_back(connection, "") {
        Ok(ReadBack::Found(record, read_receipt)) => {
            complete(operation, record, read_receipt, true)
        }
        Err(ReadBackFailure::Retry(failure)) => retry(operation.operation(), kind, failure.delay),
        _ if within_cap => retry(operation.operation(), kind, 0.0),
        _ => uncertain(operation, kind, receipt),
    }
}

fn complete<C: Creation>(
    operation: C,
    record: C::Record,
    mut receipt: Receipt,
    from_read_back: bool,
) -> MutationAttempt<C::Output> {
    if from_read_back {
        receipt
            .metadata
            .insert("foundByReadBack".into(), "true".into());
    }
    let value = operation.confirmed(record, &mut receipt);
    MutationAttempt::branch("created", value, receipt, None)
}

fn repository_credentials(credentials: Credentials) -> Result<Credentials, RequestFailure> {
    if !crate::credentials::can_write_issues(&credentials.auth_method) {
        return Err(RequestFailure::branch(
            "insufficientScope",
            FailureKind::Authorization,
            Receipt::default(),
        ));
    }
    Ok(credentials)
}

fn unprocessed<O>(
    fence: &Fence<'_>,
    operation: &str,
    kind: FailureKind,
    delay: f64,
) -> MutationAttempt<O> {
    let kind = if fence.record_can_resend().is_err() {
        FailureKind::Availability
    } else {
        kind
    };
    retry(operation, kind, delay)
}

fn retry<O>(operation: &str, kind: FailureKind, delay: f64) -> MutationAttempt<O> {
    MutationAttempt::retry(failure(operation, kind), delay)
}

fn uncertain<C: Creation>(
    operation: C,
    kind: FailureKind,
    receipt: Receipt,
) -> MutationAttempt<C::Output> {
    let failure = failure(operation.operation(), kind);
    MutationAttempt::uncertain(operation.requested(), failure, receipt)
}

fn local_error<C: Creation>(operation: C, has_possible_send: bool) -> MutationAttempt<C::Output> {
    if has_possible_send {
        return uncertain(operation, FailureKind::LocalDefect, Receipt::default());
    }
    let operation_id = operation.operation();
    RequestFailure::branch("defect", FailureKind::LocalDefect, Receipt::default())
        .mutation(operation_id, operation.requested())
}

fn failure(operation: &str, kind: FailureKind) -> Failure {
    Failure::new(
        kind,
        ID,
        operation,
        "GitHub creation could not be confirmed",
    )
}

pub(crate) fn call_marker(call: &Call<'_>) -> String {
    let digest = Sha256::digest(call.id.as_str().as_bytes());
    format!("<!-- dex-connector-call: {digest:x} -->")
}

pub(crate) fn marked_body(body: &str, marker: &str) -> Option<String> {
    if body.contains('\0') || body.chars().count() + marker.chars().count() + 2 > 65_536 {
        return None;
    }
    if body.trim().is_empty() {
        return Some(marker.into());
    }
    Some(format!("{body}\n\n{marker}"))
}

pub(crate) fn saved_number(saved: &str) -> Option<i64> {
    saved.parse::<i64>().ok().filter(|value| *value > 0)
}

pub(crate) struct ReadBackConnection<'client, 'call> {
    client: &'client Client,
    call: &'client Call<'call>,
    credentials: &'client Credentials,
}

impl ReadBackConnection<'_, '_> {
    pub(crate) fn account(&self) -> Result<String, ReadBackFailure> {
        let response = self.get("/user", [])?;
        let account: AccountRecord = serde_json::from_slice(&response.body)
            .map_err(|_| ReadBackFailure::unverifiable(response.receipt()))?;
        if !is_login(&account.login) {
            return Err(ReadBackFailure::unverifiable(response.receipt()));
        }
        Ok(account.login)
    }

    pub(crate) fn get(
        &self,
        path: &str,
        query: impl IntoIterator<Item = (&'static str, String)>,
    ) -> Result<Response, ReadBackFailure> {
        let mut credentials = self.credentials.clone();
        let response = self
            .client
            .get(self.call, &mut credentials, path, query)
            .map_err(|failure| {
                if matches!(
                    failure.kind,
                    FailureKind::ResponseTooLarge | FailureKind::Protocol
                ) {
                    ReadBackFailure::Unverifiable(failure.receipt)
                } else {
                    ReadBackFailure::Retry(RequestFailure::retry(FailureKind::Transport, 0.0))
                }
            })?;
        self.client
            .classify(&response, response.receipt())
            .map_err(|failure| {
                if failure.branch.is_none() {
                    ReadBackFailure::Retry(failure)
                } else {
                    ReadBackFailure::Unverifiable(failure.receipt)
                }
            })?;
        Ok(response)
    }
}

struct CreationSend<'a> {
    client: &'a Client,
    credentials: &'a Credentials,
    path: &'a str,
    payload: &'a [u8],
}

impl CreationSend<'_> {
    fn send(
        self,
        deadline: Instant,
    ) -> Result<(Response, bool), dex_connectors_sdk::providerhttp::ProviderHttpError> {
        self.client
            .send_creation(self.credentials, self.path, self.payload, deadline)
    }
}
