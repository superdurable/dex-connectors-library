// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::exchange::{Exchange, is_definite_refusal, rejection_kind};
use crate::generated_definitions::SendRequest;
use crate::{
    Client, CredentialProblem, OPERATION_TIMEOUT, PROVIDER, SendRequestInput, SendRequestOutput,
};
use dex_connectors_sdk::providerhttp::ProviderHttpError;
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use std::sync::Arc;
use std::time::Instant;

const OPERATION: &str = "sendRequest";
type Attempt = MutationAttempt<SendRequestOutput>;

/// Send a repeat-safe HTTP request to the configured OAuth API.
pub struct SendRequestOperation(pub(crate) Arc<Client>);

impl Mutation for SendRequestOperation {
    type Input = SendRequestInput;
    type Output = SendRequestOutput;

    fn definition(&self) -> MutationDefinition {
        SendRequest::definition()
    }

    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> Attempt {
        let plan = match self.0.plan(input) {
            Ok(plan) => plan,
            Err(error) => return failed("defect", FailureKind::Validation, &error.to_string()),
        };
        let prior_write = plan.is_write() && call.attempt().is_some_and(|attempt| attempt > 1);
        let deadline = Instant::now() + OPERATION_TIMEOUT;
        let keys = match self.0.resolve(call) {
            Ok(keys) => keys,
            Err(problem) => return credential_failure(call, problem, prior_write),
        };
        let mut result = self.0.exchange(call, &plan, &keys, deadline);
        let mut secrets = keys.secrets().to_vec();
        let replacement = if result.as_ref().is_ok_and(|answer| answer.status == 401)
            && Instant::now() < deadline
        {
            self.0.renew(call).ok().filter(|new| {
                new.has_usable_access() && new.access_token.reveal() != keys.access_token.reveal()
            })
        } else {
            None
        };
        if let Some(replacement) = &replacement {
            secrets.extend(replacement.secrets());
            result = self.0.exchange(call, &plan, replacement, deadline);
        }
        match result {
            Ok(answer) => classify(call, &answer, &secrets, plan.is_write(), prior_write),
            Err(ProviderHttpError::AddressRefusal(_)) => local_failure(
                call,
                prior_write,
                "defect",
                FailureKind::Validation,
                "The configured API address is disallowed",
            ),
            Err(error) if error.is_provably_not_sent() => retry(
                FailureKind::Availability,
                "The API could not be reached",
                0.0,
            ),
            Err(_) => retry(
                FailureKind::Transport,
                "The API did not answer completely",
                0.0,
            ),
        }
    }
}

/// Build a typed repeat-safe request Step bound to an OAuth 2.0 HTTP connection.
pub fn new_send_request_step<I>(
    config: MutationStepConfig<I, SendRequestOperation>,
) -> Result<MutationStep<I, SendRequestOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new(
            "OAuth HTTP connection provider differs",
        ));
    }
    MutationStep::new(config)
}

fn classify(
    call: &Call<'_>,
    answer: &Exchange,
    secrets: &[&str],
    is_write: bool,
    prior_write: bool,
) -> Attempt {
    let status = answer.status;
    if (200..300).contains(&status) {
        return MutationAttempt::branch(
            "completed",
            answer.output(secrets),
            answer.receipt(call, secrets),
            None,
        );
    }
    let redirect = (300..400).contains(&status);
    if redirect && is_write {
        return retry(
            FailureKind::Protocol,
            "The API redirected a write",
            answer.retry_delay(),
        );
    }
    let failure = Failure::new(
        rejection_kind(status),
        PROVIDER,
        OPERATION,
        format!("The API answered HTTP {status}"),
    );
    if is_definite_refusal(status) && prior_write {
        return MutationAttempt::uncertain(
            answer.output(secrets),
            failure,
            answer.receipt(call, secrets),
        );
    }
    if redirect || is_definite_refusal(status) {
        return MutationAttempt::branch(
            "rejected",
            answer.output(secrets),
            answer.receipt(call, secrets),
            Some(failure),
        );
    }
    let kind = match status {
        408 | 429 => FailureKind::RateLimit,
        500.. => FailureKind::Availability,
        _ => rejection_kind(status),
    };
    retry(
        kind,
        &format!("The API answered HTTP {status}"),
        answer.retry_delay(),
    )
}

fn credential_failure(call: &Call<'_>, problem: CredentialProblem, prior_write: bool) -> Attempt {
    match problem {
        CredentialProblem::Refused => local_failure(
            call,
            prior_write,
            "defect",
            if prior_write {
                FailureKind::Authentication
            } else {
                FailureKind::Validation
            },
            "The configured token endpoint address is disallowed",
        ),
        CredentialProblem::Reauthorize => local_failure(
            call,
            prior_write,
            "rejected",
            FailureKind::Authentication,
            "The OAuth authorization must be renewed in Dex Web Connections",
        ),
        CredentialProblem::Invalid => local_failure(
            call,
            prior_write,
            "defect",
            FailureKind::Authentication,
            "The connection credentials are unavailable or unusable",
        ),
        CredentialProblem::Unavailable => retry(
            FailureKind::Availability,
            "The OAuth access token could not be refreshed",
            0.0,
        ),
    }
}

fn local_failure(
    call: &Call<'_>,
    prior_write: bool,
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> Attempt {
    if prior_write {
        MutationAttempt::uncertain(
            SendRequestOutput::default(),
            Failure::new(kind, PROVIDER, OPERATION, message),
            Exchange::default().receipt(call, &[]),
        )
    } else {
        failed(branch, kind, message)
    }
}

fn failed(branch: &str, kind: FailureKind, message: &str) -> Attempt {
    MutationAttempt::branch(
        branch,
        SendRequestOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, PROVIDER, OPERATION, message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> Attempt {
    MutationAttempt::retry(Failure::new(kind, PROVIDER, OPERATION, message), delay)
}
