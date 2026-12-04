// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::exchange::{Exchange, is_definite_refusal, rejection_kind};
use crate::generated_definitions::PostNonIdempotent;
use crate::{
    Client, CredentialProblem, Credentials, OPERATION_TIMEOUT, PROVIDER, PostNonIdempotentInput,
    SendRequestOutput,
};
use dex_connectors_sdk::projectconfig::ProjectConfigError;
use dex_connectors_sdk::providerhttp::{ProviderHttpError, ProviderTransportError};
use dex_connectors_sdk::singledispatch::{DecisionKind, Fence, FenceError};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use std::sync::Arc;
use std::time::Instant;

const OPERATION: &str = "postNonIdempotent";
const WRITE_WINDOW: f64 = 5.0 / 6.0;
type Attempt = MutationAttempt<SendRequestOutput>;

/// Send a POST with one possible dispatch per Dex Step execution.
pub struct PostNonIdempotentOperation(pub(crate) Arc<Client>);

impl Mutation for PostNonIdempotentOperation {
    type Input = PostNonIdempotentInput;
    type Output = SendRequestOutput;

    fn definition(&self) -> MutationDefinition {
        PostNonIdempotent::definition()
    }

    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> Attempt {
        let plan = match self.0.plan_post(input) {
            Ok(plan) => plan,
            Err(error) => return failed("defect", FailureKind::Validation, &error.to_string()),
        };
        let Ok(fence) = Fence::with_write_window_fraction(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
            WRITE_WINDOW,
        ) else {
            return failed(
                "defect",
                FailureKind::LocalDefect,
                "The single-dispatch checkpoint is unavailable",
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return retry(
                FailureKind::Availability,
                "The single-dispatch checkpoint could not be read",
                0.0,
            );
        }
        if decision.kind != DecisionKind::SendAllowed
            || decision.prior_send_upper_bound >= call.max_sends()
        {
            return uncertain(
                call,
                &Exchange::default(),
                &[],
                FailureKind::Transport,
                "An earlier attempt may have sent the POST",
            );
        }

        let deadline = Instant::now() + OPERATION_TIMEOUT;
        let keys = match self.0.resolve(call) {
            Ok(keys) => keys,
            Err(problem) => return before_dispatch(&fence, problem),
        };
        let secrets = keys.secrets();
        let answer = match fence.dispatch(|write_deadline| {
            self.0
                .exchange(call, &plan, &keys, deadline.min(write_deadline))
        }) {
            Err(FenceError::DispatchNotAllowed) => {
                return retry(
                    FailureKind::LocalDefect,
                    "The single-dispatch checkpoint prohibited the POST",
                    0.0,
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "The POST dispatch did not start",
                    0.0,
                );
            }
            Ok(Err(ProviderHttpError::AddressRefusal(_))) => {
                let _ = fence.record_can_resend(); // The prior claim prevents an unconfirmed resend.
                return MutationAttempt::branch(
                    "defect",
                    SendRequestOutput::default(),
                    Exchange::default().receipt(call, &secrets),
                    Some(failure(
                        FailureKind::Validation,
                        "The configured API address is disallowed",
                    )),
                );
            }
            Ok(Err(error)) if error.is_provably_not_sent() => {
                return retry_unprocessed(
                    &fence,
                    FailureKind::Availability,
                    "The POST was not sent",
                    0.0,
                );
            }
            Ok(Err(error)) => {
                let partial = match error {
                    ProviderHttpError::Transport(ProviderTransportError {
                        status,
                        headers,
                        ..
                    }) => Exchange {
                        status: status.unwrap_or_default(),
                        headers: headers.unwrap_or_default(),
                        ..Exchange::default()
                    },
                    _ => Exchange::default(),
                };
                return uncertain(
                    call,
                    &partial,
                    &secrets,
                    FailureKind::Transport,
                    "The POST may have reached the API without a complete answer",
                );
            }
            Ok(Ok(answer)) => answer,
        };
        self.classify(call, &fence, &keys, &answer, deadline)
    }
}

impl PostNonIdempotentOperation {
    fn classify(
        &self,
        call: &Call<'_>,
        fence: &Fence<'_>,
        keys: &Credentials,
        answer: &Exchange,
        deadline: Instant,
    ) -> Attempt {
        let status = answer.status;
        if matches!(status, 429 | 503) {
            let kind = if status == 429 {
                FailureKind::RateLimit
            } else {
                FailureKind::Availability
            };
            return retry_unprocessed(
                fence,
                kind,
                "The API deferred the POST",
                answer.retry_delay(),
            );
        }
        let secrets = keys.secrets();
        if (200..300).contains(&status) {
            return MutationAttempt::branch(
                "completed",
                answer.output(&secrets),
                answer.receipt(call, &secrets),
                None,
            );
        }
        if status == 401 && self.renewal_allows_retry(call, keys, deadline) {
            return retry_unprocessed(
                fence,
                FailureKind::Authentication,
                "The POST was refused and OAuth renewal can proceed",
                0.0,
            );
        }
        if is_definite_refusal(status) {
            let _ = fence.record_can_resend(); // The terminal branch does not resend.
            return MutationAttempt::branch(
                "rejected",
                answer.output(&secrets),
                answer.receipt(call, &secrets),
                Some(failure(
                    rejection_kind(status),
                    &format!("The API answered HTTP {status}"),
                )),
            );
        }
        let kind = if status >= 500 {
            FailureKind::Availability
        } else {
            rejection_kind(status)
        };
        uncertain(
            call,
            answer,
            &secrets,
            kind,
            &format!("The API answered HTTP {status} without confirming the POST outcome"),
        )
    }

    fn renewal_allows_retry(&self, call: &Call<'_>, keys: &Credentials, deadline: Instant) -> bool {
        if Instant::now() >= deadline {
            return true;
        }
        match self.0.renew(call) {
            Ok(new) => {
                new.has_usable_access() && new.access_token.reveal() != keys.access_token.reveal()
            }
            Err(error) => matches!(
                error.downcast_ref::<ProjectConfigError>(),
                Some(
                    ProjectConfigError::BrokerUnavailable(_)
                        | ProjectConfigError::ExchangePending
                        | ProjectConfigError::RefreshFailed(_)
                        | ProjectConfigError::OutcomeUnknown(_)
                        | ProjectConfigError::ObjectConflict(_)
                )
            ),
        }
    }
}

/// Build a typed single-dispatch POST Step for the supplied OAuth 2.0 HTTP connection.
pub fn new_post_non_idempotent_step<I>(
    config: MutationStepConfig<I, PostNonIdempotentOperation>,
) -> Result<MutationStep<I, PostNonIdempotentOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new(
            "OAuth HTTP connection provider differs",
        ));
    }
    MutationStep::new(config)
}

fn before_dispatch(fence: &Fence<'_>, problem: CredentialProblem) -> Attempt {
    let checkpoint = fence.record_not_sent();
    match problem {
        CredentialProblem::Refused => failed(
            "defect",
            FailureKind::Validation,
            "The configured token endpoint address is disallowed",
        ),
        CredentialProblem::Reauthorize => failed(
            "rejected",
            FailureKind::Authentication,
            "The OAuth authorization must be renewed in Dex Web Connections",
        ),
        CredentialProblem::Invalid => failed(
            "defect",
            FailureKind::Authentication,
            "The connection credentials are unavailable or unusable",
        ),
        CredentialProblem::Unavailable if checkpoint.is_err() => retry(
            FailureKind::Availability,
            "The no-send checkpoint could not be recorded",
            0.0,
        ),
        CredentialProblem::Unavailable => retry(
            FailureKind::Availability,
            "The OAuth access token could not be refreshed",
            0.0,
        ),
    }
}

fn retry_unprocessed(fence: &Fence<'_>, kind: FailureKind, message: &str, delay: f64) -> Attempt {
    if fence.record_can_resend().is_err() {
        return retry(
            FailureKind::Availability,
            "The retry checkpoint could not be recorded",
            0.0,
        );
    }
    retry(kind, message, delay)
}

fn uncertain(
    call: &Call<'_>,
    answer: &Exchange,
    secrets: &[&str],
    kind: FailureKind,
    message: &str,
) -> Attempt {
    MutationAttempt::uncertain(
        answer.output(secrets),
        failure(kind, message),
        answer.receipt(call, secrets),
    )
}

fn failed(branch: &str, kind: FailureKind, message: &str) -> Attempt {
    MutationAttempt::branch(
        branch,
        SendRequestOutput::default(),
        Receipt::default(),
        Some(failure(kind, message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> Attempt {
    MutationAttempt::retry(failure(kind, message), delay)
}

fn failure(kind: FailureKind, message: &str) -> Failure {
    Failure::new(kind, PROVIDER, OPERATION, message)
}
