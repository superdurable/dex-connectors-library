// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Resend automations query inputs, results, and Step factories.

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use crate::{
    provider_fields::{present_json, resource_patch_body},
    resource_actions::acknowledged_id,
    resource_query_parameters::segment,
};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use dex_connectors_sdk::{
    CallId, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition, MutationStep,
    MutationStepConfig,
};
use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use std::collections::HashSet;
use std::sync::Arc;
/// Selects an automation.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetAutomationInput {
    /// The automation ID.
    pub id: String,
}
/// Contains safe metadata without step configurations.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct Automation {
    /// The automation ID.
    pub id: String,
    /// The automation name.
    pub name: String,
    /// Enabled or disabled.
    pub status: String,
    /// The creation timestamp.
    pub created_at: String,
    /// The update timestamp.
    pub updated_at: String,
}
/// Selects a page, optionally by status.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListAutomationsInput {
    /// Enabled or disabled; blank includes both.
    pub status: String,
    /// The page size from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// The exclusive automation cursor.
    pub after: String,
}
/// Contains one automation page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct AutomationPage {
    /// Safe automation metadata.
    pub data: Vec<Automation>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
/// Selects one run.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetAutomationRunInput {
    /// The automation ID.
    #[serde(rename = "automationId")]
    pub automation_id: String,
    /// The run ID.
    #[serde(rename = "runId")]
    pub run_id: String,
}
/// Contains run status without step outputs or errors.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct AutomationRun {
    /// The run ID.
    pub id: String,
    /// Running, completed, failed, or cancelled.
    pub status: String,
    /// The optional start timestamp.
    pub started_at: String,
    /// The optional completion timestamp.
    pub completed_at: String,
    /// The creation timestamp.
    pub created_at: String,
}
/// Selects a run page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListAutomationRunsInput {
    /// The automation ID.
    #[serde(rename = "automationId")]
    pub automation_id: String,
    /// Filters by a comma-separated list of running, completed, failed, cancelled.
    pub status: String,
    /// The page size from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// The exclusive run cursor.
    pub after: String,
}
/// Contains one run page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct AutomationRunPage {
    /// Safe run status metadata.
    pub data: Vec<AutomationRun>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
pub(super) fn decode_automation(fields: &ProviderFields) -> Option<Automation> {
    Some(Automation {
        id: fields.value_or_default("id")?,
        name: fields.value_or_default("name")?,
        status: fields.value_or_default("status")?,
        created_at: fields.value_or_default("created_at")?,
        updated_at: fields.value_or_default("updated_at")?,
    })
}
fn decode_automation_page(fields: &ProviderFields) -> Option<AutomationPage> {
    Some(AutomationPage {
        data: fields.records("data", true, decode_automation)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
fn decode_automation_run(fields: &ProviderFields) -> Option<AutomationRun> {
    Some(AutomationRun {
        id: fields.value_or_default("id")?,
        status: fields.value_or_default("status")?,
        started_at: fields.value_or_default("started_at")?,
        completed_at: fields.value_or_default("completed_at")?,
        created_at: fields.value_or_default("created_at")?,
    })
}
fn decode_automation_run_page(fields: &ProviderFields) -> Option<AutomationRunPage> {
    Some(AutomationRunPage {
        data: fields.records("data", true, decode_automation_run)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
/// Bound getAutomation query.
pub struct GetAutomationOperation(pub(crate) Arc<Client>);
impl Query for GetAutomationOperation {
    type Input = GetAutomationInput;
    type Output = Automation;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetAutomation::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.trim().is_empty() {
            return failed(
                "getAutomation",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let id = crate::queries::escape_component(&input.id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/automations/{id}"),
            "found",
            |fields| {
                let value = decode_automation(fields)?;
                (!value.id.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getAutomation to its Resend connection and branch targets.
pub fn new_get_automation_step<I>(
    config: QueryStepConfig<I, GetAutomationOperation>,
) -> Result<QueryStep<I, GetAutomationOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listAutomations query.
pub struct ListAutomationsOperation(pub(crate) Arc<Client>);
impl Query for ListAutomationsOperation {
    type Input = ListAutomationsInput;
    type Output = AutomationPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListAutomations::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !input.status.is_empty() && !matches!(input.status.as_str(), "enabled" | "disabled") {
            return failed(
                "listAutomations",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let Some(mut query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listAutomations",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        if !input.status.is_empty() {
            query.push(if query.is_empty() { '?' } else { '&' });
            query.push_str("status=");
            query.push_str(&crate::queries::escape_component(&input.status, true));
        }
        self.0.read(
            call,
            &self.definition(),
            &format!("/automations{query}"),
            "listed",
            decode_automation_page,
        )
    }
}
/// Bind listAutomations to its Resend connection and branch targets.
pub fn new_list_automations_step<I>(
    config: QueryStepConfig<I, ListAutomationsOperation>,
) -> Result<QueryStep<I, ListAutomationsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound getAutomationRun query.
pub struct GetAutomationRunOperation(pub(crate) Arc<Client>);
impl Query for GetAutomationRunOperation {
    type Input = GetAutomationRunInput;
    type Output = AutomationRun;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetAutomationRun::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.automation_id.trim().is_empty() || input.run_id.trim().is_empty() {
            return failed(
                "getAutomationRun",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let automation_id = crate::queries::escape_component(&input.automation_id, false);
        let run_id = crate::queries::escape_component(&input.run_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/automations/{automation_id}/runs/{run_id}"),
            "found",
            |fields| {
                let value = decode_automation_run(fields)?;
                (!value.id.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getAutomationRun to its Resend connection and branch targets.
pub fn new_get_automation_run_step<I>(
    config: QueryStepConfig<I, GetAutomationRunOperation>,
) -> Result<QueryStep<I, GetAutomationRunOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listAutomationRuns query.
pub struct ListAutomationRunsOperation(pub(crate) Arc<Client>);
impl Query for ListAutomationRunsOperation {
    type Input = ListAutomationRunsInput;
    type Output = AutomationRunPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListAutomationRuns::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.automation_id.trim().is_empty()
            || !input.status.is_empty()
                && !input
                    .status
                    .split(',')
                    .all(|value| matches!(value, "running" | "completed" | "failed" | "cancelled"))
        {
            return failed(
                "listAutomationRuns",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let Some(mut query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listAutomationRuns",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        if !input.status.is_empty() {
            query.push(if query.is_empty() { '?' } else { '&' });
            query.push_str("status=");
            query.push_str(&crate::queries::escape_component(&input.status, true));
        }
        let automation_id = crate::queries::escape_component(&input.automation_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/automations/{automation_id}/runs{query}"),
            "listed",
            decode_automation_run_page,
        )
    }
}
/// Bind listAutomationRuns to its Resend connection and branch targets.
pub fn new_list_automation_runs_step<I>(
    config: QueryStepConfig<I, ListAutomationRunsOperation>,
) -> Result<QueryStep<I, ListAutomationRunsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

/// Resend wire fields for UpdateAutomationInput.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct UpdateAutomationInput {
    /// Automation ID.
    pub id: String,
    /// Selected replacement name.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
    /// Selected enabled or disabled state.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub status: Option<String>,
    /// Replacement graph nodes, supplied with connections.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub steps: Option<Vec<AutomationStep>>,
    /// Replacement graph edges, including an empty list.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub connections: Option<Vec<AutomationConnection>>,
}

/// Resend wire fields for AutomationStep.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct AutomationStep {
    /// Unique graph node identifier.
    pub key: String,
    /// Provider node type.
    pub r#type: String,
    /// Required JSON value configuring this node.
    #[serde(
        deserialize_with = "present_json",
        skip_serializing_if = "Option::is_none"
    )]
    pub config: Option<Box<RawValue>>,
}

/// Resend wire fields for AutomationConnection.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct AutomationConnection {
    /// Source node key.
    pub from: String,
    /// Destination node key.
    pub to: String,
    /// Optional connection condition.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub r#type: String,
}

/// Resend wire fields for AutomationReference.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct AutomationReference {
    /// Stable Resend automation identifier.
    pub id: String,
}

impl UpdateAutomationInput {
    fn patch_body(&self) -> Option<Vec<u8>> {
        if self.name.as_ref().is_some_and(|n| n.trim().is_empty())
            || self
                .status
                .as_deref()
                .is_some_and(|s| !matches!(s, "enabled" | "disabled"))
        {
            return None;
        }
        match (&self.steps, &self.connections) {
            (None, None) => {}
            (Some(steps), Some(edges)) if valid_graph(steps, edges) => {}
            _ => return None,
        }
        resource_patch_body(self, None)
    }
}
pub(super) fn valid_graph(steps: &[AutomationStep], edges: &[AutomationConnection]) -> bool {
    if steps.is_empty() || steps.len() > 150 || !steps.iter().any(|node| node.r#type == "trigger") {
        return false;
    }
    let mut keys = HashSet::new();
    for node in steps {
        if node.key.trim().is_empty()
            || !keys.insert(node.key.as_str())
            || node.config.is_none()
            || !matches!(
                node.r#type.as_str(),
                "trigger"
                    | "send_email"
                    | "delay"
                    | "wait_for_event"
                    | "condition"
                    | "contact_update"
                    | "contact_delete"
                    | "add_to_segment"
            )
        {
            return false;
        }
    }
    edges.iter().all(|edge| {
        keys.contains(edge.from.as_str())
            && keys.contains(edge.to.as_str())
            && matches!(
                edge.r#type.as_str(),
                "" | "default"
                    | "condition_met"
                    | "condition_not_met"
                    | "timeout"
                    | "event_received"
            )
    })
}
/// The updateAutomation mutation bound to a Resend client.
pub struct UpdateAutomationOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateAutomationOperation {
    type Input = UpdateAutomationInput;
    type Output = AutomationReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateAutomation::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let invalid = || {
            crate::mutation_failure(
                "updateAutomation",
                "defect",
                FailureKind::Validation,
                "invalid Resend fields or identifier",
            )
        };
        let Some(id) = segment(&input.id) else {
            return invalid();
        };
        let path = format!("/automations/{id}");
        let Some(body) = input.patch_body() else {
            return invalid();
        };
        let response = self
            .0
            .resource_response(call, "PATCH", &path, Some(body), None);
        self.0
            .finish_mutation("updateAutomation", response, "updated", true, |fields| {
                Some(AutomationReference {
                    id: acknowledged_id(fields)?,
                })
            })
    }
}
/// Bind updateAutomation to a Resend connection and its branch targets.
pub fn new_update_automation_step<I>(
    config: MutationStepConfig<I, UpdateAutomationOperation>,
) -> Result<MutationStep<I, UpdateAutomationOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
