// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Resend account query inputs, results, and Step factories.

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
/// Selects a placeholder domain's latest claim.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetDomainClaimInput {
    /// The placeholder domain ID.
    #[serde(rename = "domainId")]
    pub domain_id: String,
}
/// The public DNS TXT challenge to publish.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DomainClaimRecord {
    /// TXT.
    pub r#type: String,
    /// The DNS record name.
    pub name: String,
    /// The publicly published DNS challenge value.
    pub value: String,
    /// The DNS time-to-live suggestion.
    pub ttl: String,
}
/// Describes an ownership claim and public DNS challenge.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DomainClaim {
    /// The provider claim ID.
    pub id: String,
    /// The claimed DNS domain.
    pub name: String,
    /// The provider claim status.
    pub status: String,
    /// The placeholder domain ID.
    pub domain_id: String,
    /// The sending region.
    pub region: String,
    /// The public DNS TXT challenge.
    pub record: DomainClaimRecord,
}
/// Selects one API request log.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetLogInput {
    /// The log ID.
    pub id: String,
}
/// Contains non-sensitive API request metadata only.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct RequestLog {
    /// The log ID.
    pub id: String,
    /// The request timestamp.
    pub created_at: String,
    /// The called API endpoint.
    pub endpoint: String,
    /// The HTTP verb.
    pub method: String,
    /// The HTTP status code.
    pub response_status: i64,
    /// Identifies the requesting client when available.
    pub user_agent: Option<String>,
}
/// Cursor and limit for listLogs.
pub type ListLogsInput = crate::PageInput;
/// Contains one log page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct RequestLogPage {
    /// Safe request metadata.
    pub data: Vec<RequestLog>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
/// Selects a clicked-link page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListBroadcastClickedLinksInput {
    /// The broadcast ID.
    pub id: String,
    /// The page size, from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// The exclusive opaque clicked-link cursor.
    pub after: String,
}
/// Counts clicks on one URL.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct BroadcastClickedLink {
    /// An opaque pagination cursor.
    pub id: String,
    /// The clicked destination.
    pub url: String,
    /// The total click count.
    pub clicks: i64,
    /// The distinct recipient click count.
    pub unique_clicks: i64,
}
/// Contains one clicked-link page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct BroadcastClickedLinkPage {
    /// Clicked-link counts.
    pub data: Vec<BroadcastClickedLink>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
fn decode_domain_claim_record(fields: &ProviderFields) -> Option<DomainClaimRecord> {
    Some(DomainClaimRecord {
        r#type: fields.value_or_default("type")?,
        name: fields.value_or_default("name")?,
        value: fields.value_or_default("value")?,
        ttl: fields.value_or_default("ttl")?,
    })
}
pub(crate) fn decode_domain_claim(fields: &ProviderFields) -> Option<DomainClaim> {
    Some(DomainClaim {
        id: fields.value_or_default("id")?,
        name: fields.value_or_default("name")?,
        status: fields.value_or_default("status")?,
        domain_id: fields.value_or_default("domain_id")?,
        region: fields.value_or_default("region")?,
        record: decode_domain_claim_record(&fields.value_or_default("record")?)?,
    })
}
fn decode_request_log(fields: &ProviderFields) -> Option<RequestLog> {
    Some(RequestLog {
        id: fields.value_or_default("id")?,
        created_at: fields.value_or_default("created_at")?,
        endpoint: fields.value_or_default("endpoint")?,
        method: fields.value_or_default("method")?,
        response_status: fields.integer("response_status")?,
        user_agent: fields.optional::<String>("user_agent").ok()?,
    })
}
fn decode_request_log_page(fields: &ProviderFields) -> Option<RequestLogPage> {
    Some(RequestLogPage {
        data: fields.records("data", true, decode_request_log)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
fn decode_broadcast_clicked_link(fields: &ProviderFields) -> Option<BroadcastClickedLink> {
    Some(BroadcastClickedLink {
        id: fields.value_or_default("id")?,
        url: fields.value_or_default("url")?,
        clicks: fields.integer("clicks")?,
        unique_clicks: fields.integer("unique_clicks")?,
    })
}
fn decode_broadcast_clicked_link_page(fields: &ProviderFields) -> Option<BroadcastClickedLinkPage> {
    Some(BroadcastClickedLinkPage {
        data: fields.records("data", true, decode_broadcast_clicked_link)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
/// Bound getDomainClaim query.
pub struct GetDomainClaimOperation(pub(crate) Arc<Client>);
impl Query for GetDomainClaimOperation {
    type Input = GetDomainClaimInput;
    type Output = DomainClaim;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetDomainClaim::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.domain_id.trim().is_empty() {
            return failed(
                "getDomainClaim",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let domain_id = crate::queries::escape_component(&input.domain_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/domains/{domain_id}/claim"),
            "found",
            |fields| {
                let value = decode_domain_claim(fields)?;
                (!value.id.is_empty() && !value.name.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getDomainClaim to its Resend connection and branch targets.
pub fn new_get_domain_claim_step<I>(
    config: QueryStepConfig<I, GetDomainClaimOperation>,
) -> Result<QueryStep<I, GetDomainClaimOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound getLog query.
pub struct GetLogOperation(pub(crate) Arc<Client>);
impl Query for GetLogOperation {
    type Input = GetLogInput;
    type Output = RequestLog;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetLog::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.trim().is_empty() {
            return failed(
                "getLog",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let id = crate::queries::escape_component(&input.id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/logs/{id}"),
            "found",
            |fields| {
                let value = decode_request_log(fields)?;
                (!value.id.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getLog to its Resend connection and branch targets.
pub fn new_get_log_step<I>(
    config: QueryStepConfig<I, GetLogOperation>,
) -> Result<QueryStep<I, GetLogOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listLogs query.
pub struct ListLogsOperation(pub(crate) Arc<Client>);
impl Query for ListLogsOperation {
    type Input = ListLogsInput;
    type Output = RequestLogPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListLogs::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listLogs",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &format!("/logs{query}"),
            "listed",
            decode_request_log_page,
        )
    }
}
/// Bind listLogs to its Resend connection and branch targets.
pub fn new_list_logs_step<I>(
    config: QueryStepConfig<I, ListLogsOperation>,
) -> Result<QueryStep<I, ListLogsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listBroadcastClickedLinks query.
pub struct ListBroadcastClickedLinksOperation(pub(crate) Arc<Client>);
impl Query for ListBroadcastClickedLinksOperation {
    type Input = ListBroadcastClickedLinksInput;
    type Output = BroadcastClickedLinkPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListBroadcastClickedLinks::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.trim().is_empty() {
            return failed(
                "listBroadcastClickedLinks",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listBroadcastClickedLinks",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        let id = crate::queries::escape_component(&input.id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/broadcasts/{id}/clicked-links{query}"),
            "listed",
            decode_broadcast_clicked_link_page,
        )
    }
}
/// Bind listBroadcastClickedLinks to its Resend connection and branch targets.
pub fn new_list_broadcast_clicked_links_step<I>(
    config: QueryStepConfig<I, ListBroadcastClickedLinksOperation>,
) -> Result<QueryStep<I, ListBroadcastClickedLinksOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
