// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use crate::{
    drive::{self, Lookup},
    exchange::{Exchange, Session},
};
use sdk::{
    CallId, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition, MutationStep,
    MutationStepConfig,
    singledispatch::{Decision, DecisionKind, Fence},
};
use std::time::Instant;

type Attempt = MutationAttempt<CreateDocumentOutput>;

/// Create a native Drive document, recovering earlier sends using its private application property.
pub struct CreateDocumentOperation {
    client: DocsClient,
}
impl DocsClient {
    /// Bind document creation and recovery to this connection.
    pub fn create_document(&self) -> CreateDocumentOperation {
        CreateDocumentOperation {
            client: self.clone(),
        }
    }
}
/// Configure the document creation Step, its input mapper and branch targets.
pub fn new_create_document_step<I>(
    config: MutationStepConfig<I, CreateDocumentOperation>,
) -> Result<MutationStep<I, CreateDocumentOperation>, ValidationError> {
    if config.connection.provider != "google" {
        return Err(ValidationError::new(
            "Google Docs requires a Google connection",
        ));
    }
    MutationStep::new(config)
}
impl Mutation for CreateDocumentOperation {
    type Input = CreateDocumentInput;
    type Output = CreateDocumentOutput;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateDocument::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> Attempt {
        if !input.validate(self.client.connection.max_text_bytes) {
            return failed(
                "defect",
                FailureKind::Validation,
                "invalid document creation input",
                Receipt::default(),
            );
        }
        let key = call.idempotency_key.as_str();
        if key.is_empty() || key.len() > 100 {
            return failed(
                "defect",
                FailureKind::LocalDefect,
                "invalid document creation key",
                Receipt::default(),
            );
        }
        let timeout = self.definition().step_defaults.execute_method_timeout;
        let deadline = Instant::now() + timeout;
        let Ok(fence) = Fence::new(call, timeout, call.max_sends()) else {
            return failed(
                "defect",
                FailureKind::LocalDefect,
                "invalid creation fence",
                Receipt::default(),
            );
        };
        let decision = fence.decide();
        let first =
            decision.kind == DecisionKind::SendAllowed && decision.prior_send_upper_bound == 0;
        let session = match self.client.connection.session(call) {
            Ok(session) => session,
            Err(true) if first => return before_send(&fence, FailureKind::Authentication),
            Err(transient) if transient || decision.kind == DecisionKind::FailClosed => {
                return retry(FailureKind::Authentication, 0.0);
            }
            Err(_) if first => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "connection credentials unavailable",
                    Receipt::default(),
                );
            }
            Err(_) => return unknown(true, FailureKind::Authentication, Receipt::default()),
        };
        CreateAttempt {
            session,
            fence,
            decision,
            call,
            deadline,
        }
        .run(input)
    }
}

struct CreateAttempt<'a, 'b> {
    session: Session<'a>,
    fence: Fence<'b>,
    decision: Decision,
    call: &'b Call<'b>,
    deadline: Instant,
}
impl CreateAttempt<'_, '_> {
    fn run(&mut self, input: &CreateDocumentInput) -> Attempt {
        if self.decision.kind == DecisionKind::FailClosed {
            return self
                .confirm(true)
                .unwrap_or_else(|| retry(FailureKind::Availability, 0.0));
        }
        let at_cap = self.decision.kind == DecisionKind::ReadBackRequired;
        let marker = self.decision.marker.as_ref();
        let saved = marker
            .map(|marker| marker.provider_id.as_str())
            .unwrap_or("");
        let possible = self.decision.prior_send_upper_bound > 0 || !saved.is_empty();
        if document::valid_id(saved, false) && marker.is_some_and(|m| m.call_id == self.call.id) {
            let response =
                match self
                    .session
                    .read_drive(self.call, &drive::file_path(saved), self.deadline)
                {
                    Ok(response) => response,
                    Err(kind) => return retry(kind, 0.0),
                };
            if response.retryable() {
                return retry(response.kind(), response.delay);
            }
            if response.success()
                && let Some(doc) = response
                    .body
                    .as_deref()
                    .and_then(|b| drive::document(b).ok())
                && doc.document_id == saved
                && self.session.safe_output(&doc)
            {
                return self.created(doc, true, &response);
            }
        }
        let lookup = self.session.read_drive(
            self.call,
            &drive::lookup_path(self.call.idempotency_key.as_str()),
            self.deadline,
        );
        let response = match lookup {
            Ok(response) if !response.retryable() => response,
            Ok(response) if possible => return retry(response.kind(), response.delay),
            Err(kind) if possible => return retry(kind, 0.0),
            _ => return before_send(&self.fence, FailureKind::Availability),
        };
        let receipt = self.session.receipt(self.call, &response, "");
        let invalid = |branch, kind, reason| {
            if possible {
                unknown(at_cap, kind, receipt.clone())
            } else {
                failed(branch, kind, reason, receipt.clone())
            }
        };
        if !response.success() {
            return invalid(
                "providerRejected",
                response.kind(),
                "Drive rejected duplicate lookup",
            );
        }
        let Some(bytes) = response.body.as_deref() else {
            return invalid(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "duplicate lookup exceeds response limit",
            );
        };
        let Ok(lookup) = Lookup::decode(bytes) else {
            return invalid(
                "invalidResponse",
                FailureKind::Protocol,
                "invalid Drive duplicate lookup",
            );
        };
        if let Some(doc) = lookup.earliest {
            if self.session.safe_output(&doc) {
                return self.created(doc, true, &response);
            }
            return invalid(
                "invalidResponse",
                FailureKind::Protocol,
                "unsafe Drive metadata",
            );
        }
        if lookup.incomplete {
            return if possible {
                retry(FailureKind::Availability, 0.0)
            } else {
                before_send(&self.fence, FailureKind::Availability)
            };
        }
        if at_cap || !saved.is_empty() {
            return unknown(at_cap, FailureKind::Transport, receipt);
        }
        let upload = drive::Upload::encode(input, self.call.idempotency_key.as_str());
        match self
            .fence
            .dispatch(|deadline| self.session.create_drive_file(&upload, deadline))
        {
            Err(_) => retry(FailureKind::Availability, 0.0),
            Ok(Ok(response)) => self.after_send(response),
            Ok(Err(error)) => self.transport_failure(error),
        }
    }
    fn created(&self, doc: CreatedDocument, earlier: bool, response: &Exchange) -> Attempt {
        let receipt = self.session.receipt(self.call, response, &doc.document_id);
        if !earlier {
            // Confirmation survives loss of this supplementary checkpoint.
            let _ = self.fence.record_provider_id(&doc.document_id);
        }
        Attempt::branch(
            "created",
            CreateDocumentOutput {
                document: doc,
                is_from_earlier_attempt: earlier,
            },
            receipt,
            None,
        )
    }
    fn confirm(&mut self, earlier: bool) -> Option<Attempt> {
        let response = self
            .session
            .read_drive(
                self.call,
                &drive::lookup_path(self.call.idempotency_key.as_str()),
                self.deadline,
            )
            .ok()?;
        if !response.success() {
            return None;
        }
        let lookup = Lookup::decode(response.body.as_deref()?).ok()?;
        let doc = lookup.earliest?;
        (!lookup.incomplete && self.session.safe_output(&doc))
            .then(|| self.created(doc, earlier, &response))
    }
    fn after_send(&mut self, response: Exchange) -> Attempt {
        let receipt = self.session.receipt(self.call, &response, "");
        let body = response.body.as_deref();
        if response.success()
            && let Some(doc) = body.and_then(|b| drive::document(b).ok())
            && self.session.safe_output(&doc)
        {
            return self.created(doc, false, &response);
        }
        let accepted_id = drive::accepted_id(body);
        if response.success() || accepted_id.is_some() {
            let kind = if body.is_none() {
                FailureKind::ResponseTooLarge
            } else {
                FailureKind::Protocol
            };
            return self.accepted(accepted_id, kind, receipt);
        }
        let kind = response.kind();
        if kind == FailureKind::RateLimit || response.status == 503 {
            return self.throttled(kind, response.delay);
        }
        if body.is_some()
            && response.status == 401
            && self.session.refresh_create_credential(self.call)
        {
            return self.can_resend(FailureKind::Authentication, 0.0);
        }
        if body.is_some()
            && matches!(
                response.status,
                400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422
            )
        {
            if self.decision.prior_send_upper_bound > 0 {
                return unknown(true, kind, receipt);
            }
            // A definite refusal remains terminal if the extra checkpoint fails.
            let _ = self.fence.record_can_resend();
            return failed(
                "providerRejected",
                kind,
                "Drive rejected document creation",
                receipt,
            );
        }
        self.reconcile(kind, receipt)
    }
    fn transport_failure(&mut self, error: ProviderHttpError) -> Attempt {
        if error.is_provably_not_sent() {
            return self.can_resend(FailureKind::Transport, 0.0);
        }
        if let ProviderHttpError::Transport(error) = error {
            match error.status {
                Some(200..=299) => {
                    return self.accepted(None, FailureKind::Transport, Receipt::default());
                }
                Some(status @ (429 | 503)) => {
                    let kind = if status == 429 {
                        FailureKind::RateLimit
                    } else {
                        FailureKind::Availability
                    };
                    return self.throttled(
                        kind,
                        parse_retry_after(error.retry_after().unwrap_or(""), SystemTime::now()),
                    );
                }
                _ => {}
            }
        }
        self.reconcile(FailureKind::Transport, Receipt::default())
    }
    fn accepted(&mut self, id: Option<String>, kind: FailureKind, receipt: Receipt) -> Attempt {
        let safe_id = id.filter(|id| self.session.safe_output(id));
        let recorded = self
            .fence
            .record_provider_id(
                safe_id
                    .as_deref()
                    .unwrap_or("dex:acceptedWithoutDocumentId"),
            )
            .is_ok();
        self.confirm(false)
            .unwrap_or_else(|| unknown(!recorded, kind, receipt))
    }
    fn reconcile(&mut self, kind: FailureKind, receipt: Receipt) -> Attempt {
        let last = self.decision.prior_send_upper_bound + 1 >= self.call.max_sends();
        self.confirm(false)
            .unwrap_or_else(|| unknown(last, kind, receipt))
    }
    fn throttled(&mut self, kind: FailureKind, delay: f64) -> Attempt {
        self.confirm(false)
            .unwrap_or_else(|| self.can_resend(kind, delay))
    }
    fn can_resend(&self, kind: FailureKind, delay: f64) -> Attempt {
        if self.fence.record_can_resend().is_err() {
            return retry(FailureKind::Availability, 0.0);
        }
        retry(kind, delay)
    }
}
fn before_send(fence: &Fence<'_>, kind: FailureKind) -> Attempt {
    if fence.record_not_sent().is_err() {
        return retry(FailureKind::Availability, 0.0);
    }
    retry(kind, 0.0)
}
fn failed(branch: &str, kind: FailureKind, reason: &str, receipt: Receipt) -> Attempt {
    Attempt::branch(
        branch,
        Default::default(),
        receipt,
        Some(Failure::new(kind, "google-docs", "createDocument", reason)),
    )
}
fn retry(kind: FailureKind, delay: f64) -> Attempt {
    Attempt::retry(
        Failure::new(
            kind,
            "google-docs",
            "createDocument",
            "document creation requires another attempt",
        ),
        delay,
    )
}
fn unknown(at_cap: bool, kind: FailureKind, receipt: Receipt) -> Attempt {
    if at_cap {
        Attempt::uncertain(
            Default::default(),
            Failure::new(
                kind,
                "google-docs",
                "createDocument",
                "document creation could not be confirmed",
            ),
            receipt,
        )
    } else {
        retry(kind, 0.0)
    }
}
