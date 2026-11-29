// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Resend automations query inputs, results, and Step factories.

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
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
fn decode_automation(fields: &ProviderFields) -> Option<Automation> {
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
