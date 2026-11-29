// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Resend templates query inputs, results, and Step factories.

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
/// Selects a template by ID or alias.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetTemplateInput {
    /// The template ID or alias.
    pub id: String,
}
/// Contains safe template metadata without message bodies or fallbacks.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct Template {
    /// The template ID.
    pub id: String,
    /// The template name.
    pub name: String,
    /// The optional lookup alias.
    pub alias: String,
    /// The optional verified sender.
    pub from: String,
    /// The optional subject.
    pub subject: String,
    /// Draft or published.
    pub status: String,
    /// The active version ID.
    pub current_version_id: String,
    /// The creation timestamp.
    pub created_at: String,
    /// The most recent update timestamp.
    pub updated_at: String,
    /// The optional publication timestamp.
    pub published_at: String,
    /// Reports whether a draft differs from the published version.
    pub has_unpublished_versions: bool,
}
/// Cursor and limit for listTemplates.
pub type ListTemplatesInput = crate::PageInput;
/// Contains one template page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct TemplatePage {
    /// Safe template metadata.
    pub data: Vec<Template>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
fn decode_template(fields: &ProviderFields) -> Option<Template> {
    Some(Template {
        id: fields.value_or_default("id")?,
        name: fields.value_or_default("name")?,
        alias: fields.value_or_default("alias")?,
        from: fields.value_or_default("from")?,
        subject: fields.value_or_default("subject")?,
        status: fields.value_or_default("status")?,
        current_version_id: fields.value_or_default("current_version_id")?,
        created_at: fields.value_or_default("created_at")?,
        updated_at: fields.value_or_default("updated_at")?,
        published_at: fields.value_or_default("published_at")?,
        has_unpublished_versions: fields.value_or_default("has_unpublished_versions")?,
    })
}
fn decode_template_page(fields: &ProviderFields) -> Option<TemplatePage> {
    Some(TemplatePage {
        data: fields.records("data", true, decode_template)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
/// Bound getTemplate query.
pub struct GetTemplateOperation(pub(crate) Arc<Client>);
impl Query for GetTemplateOperation {
    type Input = GetTemplateInput;
    type Output = Template;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTemplate::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.trim().is_empty() {
            return failed(
                "getTemplate",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let id = crate::queries::escape_component(&input.id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/templates/{id}"),
            "found",
            |fields| {
                let value = decode_template(fields)?;
                (!value.id.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getTemplate to its Resend connection and branch targets.
pub fn new_get_template_step<I>(
    config: QueryStepConfig<I, GetTemplateOperation>,
) -> Result<QueryStep<I, GetTemplateOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listTemplates query.
pub struct ListTemplatesOperation(pub(crate) Arc<Client>);
impl Query for ListTemplatesOperation {
    type Input = ListTemplatesInput;
    type Output = TemplatePage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListTemplates::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listTemplates",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &format!("/templates{query}"),
            "listed",
            decode_template_page,
        )
    }
}
/// Bind listTemplates to its Resend connection and branch targets.
pub fn new_list_templates_step<I>(
    config: QueryStepConfig<I, ListTemplatesOperation>,
) -> Result<QueryStep<I, ListTemplatesOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
