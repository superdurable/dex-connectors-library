// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, TimeEntry, TimeEntryActionInput, deletes::harvest_mutation_step,
    generated_definitions::StopTimeEntry, provider_fields::BalanceFields, records,
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError, providerhttp,
};
use std::sync::Arc;

/// Stops a timer and checks its running state before repeating a previous attempt.
pub struct HarvestTimerStop {
    client: Arc<Client>,
}

impl Client {
    /// Bind the stopTimeEntry Mutation to this Harvest account.
    pub fn stop_time_entry(self: &Arc<Self>) -> HarvestTimerStop {
        HarvestTimerStop {
            client: self.clone(),
        }
    }
}

impl Mutation for HarvestTimerStop {
    type Input = TimeEntryActionInput;
    type Output = TimeEntry;
    fn definition(&self) -> MutationDefinition {
        StopTimeEntry::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<TimeEntry> {
        if input.id <= 0 {
            return MutationAttempt::branch(
                "defect",
                TimeEntry::default(),
                Receipt::default(),
                Some(Failure::new(
                    FailureKind::Validation,
                    "harvest",
                    "stopTimeEntry",
                    "Invalid Harvest time entry ID",
                )),
            );
        }
        let path = format!("/time_entries/{}", input.id);
        if call.attempt().unwrap_or(1) > 1
            && let Some(confirmation) = self.read_timer_state(call, &path)
        {
            return confirmation;
        }
        self.client.dispatch_patch(
            call,
            "stopTimeEntry",
            &format!("{path}/stop"),
            None,
            "stopped",
            records::time_entry,
        )
    }
}
impl HarvestTimerStop {
    fn read_timer_state(&self, call: &Call<'_>, path: &str) -> Option<MutationAttempt<TimeEntry>> {
        let failure = |kind, message| Failure::new(kind, "harvest", "stopTimeEntry", message);
        let retry = |kind, message| Some(MutationAttempt::retry(failure(kind, message), 0.0));
        let key = match self.client.credentials.resolve(call) {
            Ok(key) if providerhttp::is_header_safe_credential(key.reveal()) => key,
            _ => {
                return retry(
                    FailureKind::Authentication,
                    "Cannot confirm the earlier stop",
                );
            }
        };
        let request = self.client.account_request("GET", path, &key);
        let Ok(mut response) = self.client.http.send_traced(&request) else {
            return retry(FailureKind::Transport, "Cannot read the timer state");
        };
        if response.status() == 404 {
            return Some(MutationAttempt::branch(
                "notFound",
                TimeEntry::default(),
                Receipt::default(),
                Some(failure(
                    FailureKind::NotFound,
                    "Harvest time entry was not found",
                )),
            ));
        }
        if response.status() != 200 {
            return retry(FailureKind::Availability, "Timer read-back is unavailable");
        }
        let Ok(body) =
            providerhttp::read_bounded_body(&mut response, self.client.config.max_response_bytes)
        else {
            return retry(FailureKind::Transport, "Timer read-back was interrupted");
        };
        let Ok(record) = serde_json::from_str::<BalanceFields>(&String::from_utf8_lossy(&body))
        else {
            return retry(FailureKind::Protocol, "Invalid Harvest timer state");
        };
        match record.optional::<bool>("is_running") {
            Ok(Some(true)) => None,
            Ok(Some(false)) => match records::time_entry(record) {
                Some(entry) => Some(MutationAttempt::branch(
                    "stopped",
                    entry,
                    Receipt::default(),
                    None,
                )),
                None => retry(FailureKind::Protocol, "Invalid stopped Harvest time entry"),
            },
            _ => retry(FailureKind::Protocol, "Missing Harvest timer state"),
        }
    }
}
/// Configure the timer stop Step and its stopped branch.
pub fn new_stop_time_entry_step<I>(
    config: MutationStepConfig<I, HarvestTimerStop>,
) -> Result<MutationStep<I, HarvestTimerStop>, ValidationError> {
    harvest_mutation_step(config)
}
