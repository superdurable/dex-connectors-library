// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// GetLeadInput selects one Meta lead.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetLeadInput {
    /// LeadID is the numeric ID from a leadgen webhook or Ads Manager.
    pub lead_id: String,
}

/// LeadMetadata excludes form answers, which may contain sensitive personal data.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct LeadMetadata {
    /// ID is the stable Meta lead ID.
    pub id: String,
    /// FormID identifies the originating lead form.
    pub form_id: String,
    /// AdID identifies the originating ad when present.
    pub ad_id: String,
    /// CreatedTime is Meta's raw lead creation timestamp.
    pub created_time: String,
}

/// ListLeadFormsInput selects a Facebook Page and an optional pagination cursor.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListLeadFormsInput {
    /// PageID is the numeric Page ID from Meta Business Suite.
    pub page_id: String,
    /// After is Meta's opaque cursor from a prior page; blank starts at the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub after: String,
}

/// LeadFormMetadata contains a form's public identity and status.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct LeadFormMetadata {
    /// ID is the stable Meta lead-form ID.
    pub id: String,
    /// Name is the untrusted display name.
    pub name: String,
    /// Status is Meta's form status.
    pub status: String,
}

/// LeadFormsPage contains one bounded page of lead forms.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct LeadFormsPage {
    /// Forms are the form identities in provider order.
    pub forms: Vec<LeadFormMetadata>,
    /// NextCursor is blank when Meta reported no later page.
    pub next_cursor: String,
}

/// ListLeadsInput selects one page of leads from a Page lead form.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListLeadsInput {
    /// FormID is the numeric form ID returned by listLeadForms.
    pub form_id: String,
    /// After is an opaque cursor from an earlier page; blank starts at the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub after: String,
}

/// LeadsPage contains one ordered page of lead identities without form answers.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct LeadsPage {
    /// Leads are the lead identities returned by Meta.
    pub leads: Vec<LeadMetadata>,
    /// NextCursor is blank when there is no later page.
    pub next_cursor: String,
}
