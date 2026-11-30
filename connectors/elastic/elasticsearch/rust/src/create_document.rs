// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, CreateDocumentInput, IndexedDocument, generated_definitions,
    wire::{RequestKind, valid_index},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
    singledispatch::{DecisionKind, Fence},
};
use std::sync::Arc;

/// Creates an Elasticsearch document with a generated ID and a durable send limit.
pub struct CreateDocumentOperation(pub(crate) Arc<Client>);
impl Mutation for CreateDocumentOperation {
    type Input = CreateDocumentInput;
    type Output = IndexedDocument;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateDocument::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let failure =
            |kind, message| Failure::new(kind, "elasticsearch", "createDocument", message);
        let retry = |kind, message| MutationAttempt::retry(failure(kind, message), 0.0);
        let branch = |name, kind, message| {
            MutationAttempt::branch(
                name,
                IndexedDocument::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let uncertain = || {
            MutationAttempt::uncertain(
                IndexedDocument::default(),
                failure(
                    FailureKind::Availability,
                    "Elasticsearch creation could not be confirmed within the send cap",
                ),
                Receipt::default(),
            )
        };
        let created = |id: &str| {
            MutationAttempt::branch(
                "created",
                IndexedDocument {
                    index: input.index.clone(),
                    id: id.to_owned(),
                },
                Receipt::default(),
                None,
            )
        };
        let Ok(source) = serde_json::to_vec(&input.source) else {
            return branch("defect", FailureKind::Validation, "Invalid document source");
        };
        if !valid_index(&input.index)
            || !input.source.is_object()
            || source.len() > self.0.config.max_document_bytes
        {
            return branch(
                "defect",
                FailureKind::Validation,
                "Invalid index or document source",
            );
        }
        let Ok(fence) = Fence::new_requiring_dispatch_checkpoint(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return branch(
                "defect",
                FailureKind::LocalDefect,
                "Cannot initialize document dispatch fence",
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return retry(
                FailureKind::Availability,
                "Cannot trust the document creation checkpoint",
            );
        }
        if let Some(id) = decision
            .marker
            .as_ref()
            .map(|m| m.provider_id.as_str())
            .filter(|id| !id.is_empty())
        {
            let Ok(url) = self.0.document_url(&input.index, "_doc", id) else {
                return retry(
                    FailureKind::Availability,
                    "Cannot verify the checkpointed document ID",
                );
            };
            match self.0.send(call, "GET", url, None, RequestKind::Document) {
                Ok(r)
                    if r.status == 200
                        && r.body["_index"] == input.index
                        && r.body["_id"] == id
                        && r.body["found"] == true =>
                {
                    return created(id);
                }
                Ok(r) if r.status == 404 => (),
                Ok(_) => {
                    return retry(FailureKind::Protocol, "Document read-back was inconclusive");
                }
                Err(issue) if issue.branch.is_some() => {
                    return retry(
                        FailureKind::Availability,
                        "Cannot verify the checkpointed document ID",
                    );
                }
                Err(issue) => {
                    return MutationAttempt::retry(issue.failure("createDocument"), issue.delay);
                }
            }
        }
        if decision.kind == DecisionKind::ReadBackRequired {
            return uncertain();
        }
        let url = format!("{}/{}/_doc", self.0.config.cluster_url, input.index);
        let checkpoint_failure = || {
            retry(
                FailureKind::Availability,
                "Cannot checkpoint the document creation outcome",
            )
        };
        let reply = match fence.dispatch(|deadline| {
            self.0.send(
                call,
                "POST",
                url,
                Some(source),
                RequestKind::Creation(deadline),
            )
        }) {
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Document creation was not dispatched",
                );
            }
            Ok(Err(issue)) => {
                if issue.can_resend
                    || (issue.branch.is_some() && decision.prior_send_upper_bound == 0)
                {
                    if fence.record_can_resend().is_err() {
                        return checkpoint_failure();
                    }
                    if let Some(name) = issue.branch {
                        return branch(name, issue.kind, issue.message);
                    }
                }
                return MutationAttempt::retry(issue.failure("createDocument"), issue.delay);
            }
            Ok(Ok(reply)) => reply,
        };
        if reply.status != 201 {
            let body = &reply.body;
            let refusal = matches!(
                reply.status,
                400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422
            ) && ["type", "reason"]
                .iter()
                .all(|k| body["error"][k].as_str().is_some_and(|v| !v.is_empty()))
                && (body["_id"].is_null() || body["_id"] == "");
            if refusal && decision.prior_send_upper_bound == 0 {
                if fence.record_can_resend().is_err() {
                    return checkpoint_failure();
                }
                return branch(
                    "providerRejected",
                    reply.rejected().kind,
                    "Elasticsearch rejected document creation",
                );
            }
            if decision.prior_send_upper_bound + 1 >= call.max_sends() {
                return uncertain();
            }
            return retry(
                FailureKind::Availability,
                "Elasticsearch creation outcome is unknown",
            );
        }
        let id = reply.body["_id"].as_str().unwrap_or_default();
        if reply.body["_index"] != input.index
            || reply.body["result"] != "created"
            || self.0.document_url(&input.index, "_doc", id).is_err()
        {
            return retry(
                FailureKind::Protocol,
                "Elasticsearch creation confirmation is unusable",
            );
        }
        if fence.record_provider_id(id).is_err() {
            return checkpoint_failure();
        }
        created(id)
    }
}
/// Construct a bounded document creation Step using the configured connection and branches.
pub fn new_create_document_step<I>(
    config: MutationStepConfig<I, CreateDocumentOperation>,
) -> Result<MutationStep<I, CreateDocumentOperation>, ValidationError> {
    if config.connection.provider != "elasticsearch" {
        return Err(ValidationError::new("connection provider differs"));
    }
    MutationStep::new(config)
}
