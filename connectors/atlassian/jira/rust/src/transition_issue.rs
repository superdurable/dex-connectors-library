// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    client::{ReadError, Response, Session, status_kind},
    fenced_write::{decode, rejected_fields},
    generated_definitions::TransitionIssue,
    issue::{ISSUE_KEY, IssueStatus, NUMERIC_ID, WireStatus, issue_id_or_key},
    queries::{call_receipt, check_provider},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use regex::{Regex, RegexBuilder};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::sync::Arc;

const OPERATION: &str = "transitionIssue";
const MAXIMUM_TRANSITIONS: usize = 50;

/// Selects a Jira transition by ID, name, or destination status.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TransitionIssueInput {
    /// Issue key or numeric ID.
    pub issue_id_or_key: String,
    /// Optional numeric workflow transition ID.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub transition_id: String,
    /// Optional workflow transition name, compared without case.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub transition_name: String,
    /// Optional destination status name, compared without case.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub destination_status_name: String,
    /// Optional Jira resolution name for the transition screen.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub resolution_name: String,
}

/// One transition available from an issue's current status.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TransitionReference {
    /// Stable Jira transition ID.
    pub id: String,
    /// Jira workflow transition name.
    pub name: String,
    /// Status reached when Jira applies the transition.
    pub destination_status: IssueStatus,
}

/// The observed issue state and transition outcome.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TransitionIssueOutput {
    /// Numeric Jira issue ID.
    pub issue_id: String,
    /// Current Jira issue key.
    pub issue_key: String,
    /// Issue status read before this attempt sent anything.
    pub previous_status: IssueStatus,
    /// Observed status after the attempt.
    pub status: IssueStatus,
    /// Matched transition, when known.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub transition: Option<TransitionReference>,
    /// Whether the issue was already in the destination at the start of this attempt.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub is_already_in_destination_status: bool,
    /// Up to 50 available transitions on the transitionUnavailable branch.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub available_transitions: Vec<TransitionReference>,
    /// Bounded, safe Jira field IDs on a definite refusal.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub rejected_field_ids: Vec<String>,
}

/// Jira workflow mutation with a durable source and destination checkpoint.
pub struct TransitionIssueOperation(Arc<Client>);

impl Client {
    /// Bind transitionIssue to this Jira connection.
    pub fn transition_issue(self: &Arc<Self>) -> TransitionIssueOperation {
        TransitionIssueOperation(Arc::clone(self))
    }
}

/// Bind transitionIssue to a synchronous Dex Step with an Atlassian connection.
pub fn new_transition_issue_step<Input>(
    config: MutationStepConfig<Input, TransitionIssueOperation>,
) -> Result<MutationStep<Input, TransitionIssueOperation>, ValidationError> {
    check_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

type Attempt = MutationAttempt<TransitionIssueOutput>;

impl Mutation for TransitionIssueOperation {
    type Input = TransitionIssueInput;
    type Output = TransitionIssueOutput;

    fn definition(&self) -> MutationDefinition {
        TransitionIssue::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> Attempt {
        let selection = match Selection::new(input) {
            Ok(selection) => selection,
            Err(message) => {
                return empty_branch(
                    "defect",
                    FailureKind::Validation,
                    message,
                    Receipt::default(),
                );
            }
        };
        let Some(attempt) = call.attempt() else {
            return empty_branch(
                "defect",
                FailureKind::LocalDefect,
                "Jira transition requires a Dex Execute context",
                Receipt::default(),
            );
        };
        let history = match call.last_heartbeat_value() {
            Ok(value) => History::read(value, call.id.as_str(), attempt),
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Jira transition checkpoint is unreadable",
                    0.0,
                );
            }
        };
        let mut session = match self.0.start_session(call) {
            Ok(session) => session,
            Err(error) => {
                if matches!(error, ReadError::Retry(..)) || !history.can_select {
                    history.record_not_sent(call, attempt);
                }
                return read_attempt(error, &history, Receipt::default());
            }
        };
        let path = format!("/issue/{}", selection.issue);
        let (snapshot, receipt) = match self.read_issue(call, &mut session, &path, selection.issue)
        {
            Ok(result) => result,
            Err((error, receipt)) => {
                if matches!(error, ReadError::Retry(..)) {
                    history.record_not_sent(call, attempt);
                }
                return read_attempt(error, &history, *receipt);
            }
        };
        let mut output = snapshot.output();
        if let Some(plan) = history.plan {
            if snapshot.status.id == plan.destination_status_id {
                output.is_already_in_destination_status = true;
                output.transition = Some(TransitionReference {
                    id: plan.transition_id,
                    name: plan.transition_name,
                    destination_status: output.status.clone(),
                });
                return transitioned(output, receipt);
            }
            if snapshot.status.id == plan.source_status_id
                && let Some(chosen) = snapshot.transitions.iter().find(|candidate| {
                    candidate.id == plan.transition_id
                        && candidate.destination_status.id == plan.destination_status_id
                })
            {
                return self.send(
                    call,
                    &mut session,
                    &path,
                    selection.resolution_name,
                    chosen,
                    output,
                );
            }
            let message = if snapshot.status.id == plan.source_status_id {
                "The recorded Jira transition is no longer available"
            } else {
                "The Jira issue moved to a status outside the recorded transition"
            };
            return unavailable(
                output,
                snapshot.transitions,
                FailureKind::Conflict,
                message,
                receipt,
            );
        }
        if selection
            .destination
            .as_ref()
            .is_some_and(|name| name.is_match(&snapshot.status.name))
        {
            output.is_already_in_destination_status = true;
            return transitioned(output, receipt);
        }
        let mut matches = snapshot
            .transitions
            .iter()
            .filter(|candidate| selection.matches(candidate));
        let first = matches.next();
        let is_ambiguous = matches.next().is_some();
        if let Some(chosen) = first
            && !is_ambiguous
            && chosen.destination_status.id == snapshot.status.id
        {
            output.transition = Some(chosen.clone());
            output.is_already_in_destination_status = true;
            return transitioned(output, receipt);
        }
        if !history.can_select {
            return retry(
                FailureKind::Availability,
                "An earlier Jira attempt may have transitioned the issue without a checkpoint",
                0.0,
            );
        }
        let chosen = match (first, is_ambiguous) {
            (Some(chosen), false) => chosen,
            _ => {
                let (kind, message) = if is_ambiguous {
                    (
                        FailureKind::Validation,
                        "Multiple Jira transitions match the request; set transitionId",
                    )
                } else {
                    (
                        FailureKind::Conflict,
                        "No available Jira transition matches the request",
                    )
                };
                return unavailable(output, snapshot.transitions, kind, message, receipt);
            }
        };
        let checkpoint = json!({
            "callId": call.id.as_str(), "attempt": attempt, "transitionId": chosen.id,
            "transitionName": chosen.name, "sourceStatusId": snapshot.status.id,
            "destinationStatusId": chosen.destination_status.id,
        });
        if call.record_heartbeat_value(checkpoint).is_err() {
            history.record_not_sent(call, attempt);
            return retry(
                FailureKind::Availability,
                "Jira transition checkpoint could not be recorded",
                0.0,
            );
        }
        self.send(
            call,
            &mut session,
            &path,
            selection.resolution_name,
            chosen,
            output,
        )
    }
}

impl TransitionIssueOperation {
    fn read_issue(
        &self,
        call: &Call<'_>,
        session: &mut Session,
        path: &str,
        requested_issue: &str,
    ) -> Result<(Snapshot, Receipt), (ReadError, Box<Receipt>)> {
        let request = format!("{path}?expand=transitions&fields=status");
        let response = self
            .0
            .exchange_site(call, session, "GET", &request, None, None)
            .map_err(|_| {
                (
                    ReadError::Retry(
                        FailureKind::Transport,
                        "Jira issue is temporarily unavailable",
                        0.0,
                    ),
                    Box::new(transition_receipt(call, "", requested_issue)),
                )
            })?;
        let receipt = transition_receipt(call, &response.id, requested_issue);
        let snapshot =
            read_snapshot(response).map_err(|error| (error, Box::new(receipt.clone())))?;
        let receipt = Receipt {
            provider_object_id: snapshot.key.clone(),
            ..receipt
        };
        Ok((snapshot, receipt))
    }

    fn send(
        &self,
        call: &Call<'_>,
        session: &mut Session,
        path: &str,
        resolution: &str,
        chosen: &TransitionReference,
        mut output: TransitionIssueOutput,
    ) -> Attempt {
        output.transition = Some(chosen.clone());
        let mut body = json!({"transition":{"id":chosen.id}});
        if !resolution.is_empty() {
            body["fields"] = json!({"resolution":{"name":resolution}});
        }
        let path_for_write = format!("{path}/transitions");
        let body = body.to_string();
        // An explicit 401 authorizes credential refresh and one resubmission.
        let response = match self.0.exchange_site(
            call,
            session,
            "POST",
            &path_for_write,
            Some(body.as_bytes()),
            None,
        ) {
            Ok(response) => response,
            Err(error) if error.is_provably_not_sent() => {
                return retry(FailureKind::Transport, "Jira could not be reached", 0.0);
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Jira did not confirm the transition",
                    0.0,
                );
            }
        };
        let receipt = transition_receipt(call, &response.id, &output.issue_key);
        match response.status {
            200..=299 => {
                output.status = chosen.destination_status.clone();
                transitioned(output, receipt)
            }
            404 if response.body.is_ok() => MutationAttempt::branch(
                "notFound",
                output,
                receipt,
                Some(failure(
                    FailureKind::NotFound,
                    "Jira issue was not found or is not visible",
                )),
            ),
            429 => retry(
                FailureKind::RateLimit,
                "Jira rate limited the transition",
                response.delay,
            ),
            503 => retry(
                FailureKind::Availability,
                "Jira transitions are temporarily unavailable",
                response.delay,
            ),
            status if definite_refusal(status) && response.body.is_ok() => {
                let Ok((reread, _)) = self.read_issue(call, session, path, &output.issue_key)
                else {
                    return retry(
                        FailureKind::Availability,
                        "Jira refused the transition and the issue could not be read back",
                        0.0,
                    );
                };
                output.status = reread.status;
                if output.status.id == chosen.destination_status.id {
                    return transitioned(output, receipt);
                }
                output.rejected_field_ids = rejected_fields(response.body.ok().flatten());
                let mut message = format!("Jira rejected the transition with HTTP {status}");
                if !output.rejected_field_ids.is_empty() {
                    message.push_str(&format!(
                        " (fields: {})",
                        output.rejected_field_ids.join(", ")
                    ));
                }
                MutationAttempt::branch(
                    "providerRejected",
                    output,
                    receipt,
                    Some(failure(status_kind(status), message)),
                )
            }
            0..=399 => retry(
                FailureKind::Protocol,
                "Jira returned an unexpected status for the transition",
                0.0,
            ),
            409 => retry(
                FailureKind::Conflict,
                "Jira reported a conflicting update",
                response.delay,
            ),
            _ => retry(
                FailureKind::Availability,
                "Jira did not confirm the transition",
                response.delay,
            ),
        }
    }
}

struct Selection<'input> {
    issue: &'input str,
    id: &'input str,
    name: Option<Regex>,
    destination: Option<Regex>,
    resolution_name: &'input str,
}

impl<'input> Selection<'input> {
    fn new(input: &'input TransitionIssueInput) -> Result<Self, String> {
        let issue = issue_id_or_key(&input.issue_id_or_key)
            .ok_or("issueIdOrKey must be an issue key or numeric ID")?;
        let id = input.transition_id.trim();
        if !id.is_empty() && !NUMERIC_ID.is_match(id) {
            return Err("transitionId must be a numeric transition ID".into());
        }
        let name = folded_name(validate_text(&input.transition_name, "transitionName")?)?;
        let destination = folded_name(validate_text(
            &input.destination_status_name,
            "destinationStatusName",
        )?)?;
        let resolution_name = validate_text(&input.resolution_name, "resolutionName")?;
        if id.is_empty() && name.is_none() && destination.is_none() {
            return Err("set transitionId, transitionName, or destinationStatusName".into());
        }
        Ok(Self {
            issue,
            id,
            name,
            destination,
            resolution_name,
        })
    }

    fn matches(&self, candidate: &TransitionReference) -> bool {
        (self.id.is_empty() || candidate.id == self.id)
            && self
                .name
                .as_ref()
                .is_none_or(|name| name.is_match(candidate.name.trim()))
            && self
                .destination
                .as_ref()
                .is_none_or(|name| name.is_match(&candidate.destination_status.name))
    }
}

fn validate_text<'input>(value: &'input str, field: &str) -> Result<&'input str, String> {
    let value = value.trim();
    if value.chars().count() > 255 || value.bytes().any(|byte| byte < b' ' || byte == 127) {
        return Err(format!(
            "{field} must be a single line of up to 255 characters without controls"
        ));
    }
    Ok(value)
}

fn folded_name(value: &str) -> Result<Option<Regex>, String> {
    if value.is_empty() {
        return Ok(None);
    }
    RegexBuilder::new(&format!(r"\A{}\z", regex::escape(value)))
        .case_insensitive(true)
        .build()
        .map(Some)
        .map_err(|_| "Jira workflow selector could not be compared".into())
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct Checkpoint {
    call_id: String,
    attempt: u32,
    transition_id: String,
    transition_name: String,
    source_status_id: String,
    destination_status_id: String,
    state: String,
    provider_id: String,
}

struct History {
    can_select: bool,
    plan: Option<Checkpoint>,
}

impl History {
    fn read(heartbeat: Option<Value>, call_id: &str, attempt: u32) -> Self {
        let mut history = Self {
            can_select: attempt == 1,
            plan: None,
        };
        let Some(value) = heartbeat else {
            return history;
        };
        let Some(root) = decode::<Checkpoint>(Some(value.clone())) else {
            return history;
        };
        if root.state.is_empty()
            && root.call_id == call_id
            && !root.transition_id.is_empty()
            && !root.source_status_id.is_empty()
            && !root.destination_status_id.is_empty()
        {
            return Self {
                can_select: false,
                plan: Some(root),
            };
        }
        let marker = if root.state.is_empty() {
            value
                .get("singleDispatchMarkers")
                .and_then(|markers| markers.get(call_id))
                .cloned()
                .and_then(|value| decode::<Checkpoint>(Some(value)))
        } else {
            Some(root)
        };
        if marker.is_some_and(|marker| {
            marker.call_id == call_id
                && Some(marker.attempt) == attempt.checked_sub(1)
                && marker.provider_id.is_empty()
                && matches!(marker.state.as_str(), "notSent" | "canResend")
        }) {
            history.can_select = true;
        }
        history
    }

    fn record_not_sent(&self, call: &Call<'_>, attempt: u32) {
        if self.can_select && self.plan.is_none() {
            // A missed heartbeat makes the next attempt read without sending.
            let _ = call.record_heartbeat_value(
                json!({"callId":call.id.as_str(),"attempt":attempt,"state":"notSent"}),
            );
        }
    }
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct IssueResource {
    id: String,
    key: String,
    fields: IssueFields,
    transitions: Option<Vec<WireTransition>>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct IssueFields {
    status: Option<WireStatus>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct WireTransition {
    id: String,
    name: String,
    to: Option<WireStatus>,
}

struct Snapshot {
    id: String,
    key: String,
    status: IssueStatus,
    transitions: Vec<TransitionReference>,
}

impl Snapshot {
    fn decode(resource: Option<Value>) -> Option<Self> {
        let issue: IssueResource = decode(resource)?;
        if !NUMERIC_ID.is_match(&issue.id) || !ISSUE_KEY.is_match(&issue.key) {
            return None;
        }
        Some(Self {
            id: issue.id,
            key: issue.key,
            status: issue.fields.status?.into(),
            transitions: issue
                .transitions
                .unwrap_or_default()
                .into_iter()
                .filter_map(|item| {
                    if item.id.is_empty() {
                        return None;
                    }
                    Some(TransitionReference {
                        id: item.id,
                        name: item.name,
                        destination_status: item.to?.into(),
                    })
                })
                .take(MAXIMUM_TRANSITIONS)
                .collect(),
        })
    }

    fn output(&self) -> TransitionIssueOutput {
        TransitionIssueOutput {
            issue_id: self.id.clone(),
            issue_key: self.key.clone(),
            previous_status: self.status.clone(),
            status: self.status.clone(),
            ..TransitionIssueOutput::default()
        }
    }
}

fn read_snapshot(response: Response) -> Result<Snapshot, ReadError> {
    match response.status {
        200..=299 => match response.body {
            Ok(document) => Snapshot::decode(document).ok_or(ReadError::Retry(
                FailureKind::Protocol,
                "Jira returned an invalid issue or transition list",
                0.0,
            )),
            Err(kind) => Err(ReadError::Retry(
                kind,
                "Jira issue response was unusable",
                0.0,
            )),
        },
        429 => Err(ReadError::Retry(
            FailureKind::RateLimit,
            "Jira rate limited the issue read",
            response.delay,
        )),
        404 if response.body.is_ok() => Err(ReadError::Branch(
            "notFound",
            FailureKind::NotFound,
            "Jira issue was not found or is not visible",
        )),
        status if definite_refusal(status) && response.body.is_ok() => Err(ReadError::Branch(
            "providerRejected",
            status_kind(status),
            "Jira rejected the issue read",
        )),
        400.. => Err(ReadError::Retry(
            FailureKind::Availability,
            "Jira issue response cannot confirm its status",
            response.delay,
        )),
        _ => Err(ReadError::Retry(
            FailureKind::Protocol,
            "Jira returned an unexpected status for the issue read",
            0.0,
        )),
    }
}

fn definite_refusal(status: u16) -> bool {
    matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
}

fn read_attempt(error: ReadError, history: &History, receipt: Receipt) -> Attempt {
    match error {
        ReadError::Retry(kind, message, delay) => retry(kind, message, delay),
        ReadError::Branch("defect", kind, message) if !history.can_select => {
            retry(kind, message, 0.0)
        }
        ReadError::Branch(branch, kind, message) => empty_branch(branch, kind, message, receipt),
    }
}

fn transition_receipt(call: &Call<'_>, request_id: &str, issue: &str) -> Receipt {
    Receipt {
        provider_object_id: issue.into(),
        provider_request_id: request_id.into(),
        ..call_receipt(call)
    }
}

fn unavailable(
    mut output: TransitionIssueOutput,
    transitions: Vec<TransitionReference>,
    kind: FailureKind,
    message: &str,
    receipt: Receipt,
) -> Attempt {
    output.available_transitions = transitions;
    MutationAttempt::branch(
        "transitionUnavailable",
        output,
        receipt,
        Some(failure(kind, message)),
    )
}

fn transitioned(output: TransitionIssueOutput, receipt: Receipt) -> Attempt {
    MutationAttempt::branch("transitioned", output, receipt, None)
}

fn empty_branch(
    branch: &str,
    kind: FailureKind,
    message: impl Into<String>,
    receipt: Receipt,
) -> Attempt {
    MutationAttempt::branch(
        branch,
        TransitionIssueOutput::default(),
        receipt,
        Some(failure(kind, message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> Attempt {
    MutationAttempt::retry(failure(kind, message), delay)
}

fn failure(kind: FailureKind, message: impl Into<String>) -> Failure {
    Failure::new(kind, "jira", OPERATION, message)
}
