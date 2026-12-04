// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
/// Selects the current account's usage counters.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetUsageInput {
    /// Period is all, daily, or monthly; blank means all.
    pub period: String,
}
/// Filters aggregate email metrics.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetEmailMetricsInput {
    /// StartDate is the inclusive ISO 8601 date or datetime; blank uses Resend's default.
    #[serde(rename = "startDate")]
    pub start_date: String,
    /// EndDate is the exclusive ISO 8601 date or datetime; blank means now.
    #[serde(rename = "endDate")]
    pub end_date: String,
    /// Timezone is an IANA timezone; blank uses UTC.
    pub timezone: String,
    /// Granularity is hourly, daily, weekly, or monthly; blank uses daily.
    pub granularity: String,
    /// Metrics names the requested measures; empty uses all available measures.
    pub metrics: Vec<String>,
    /// Dimensions names period, domain, email, or broadcast groupings.
    pub dimensions: Vec<String>,
    /// DomainIDs filters to at most 100 sending domain IDs.
    #[serde(rename = "domainIds")]
    pub domain_ids: Vec<String>,
    /// EmailIDs filters to at most 100 email IDs.
    #[serde(rename = "emailIds")]
    pub email_ids: Vec<String>,
    /// BroadcastIDs filters to at most 100 broadcast IDs.
    #[serde(rename = "broadcastIds")]
    pub broadcast_ids: Vec<String>,
}
/// Reports message counts in one period.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UsageCounters {
    /// Used is sent plus received messages.
    pub used: i64,
    /// Limit is nil when the period has no configured limit.
    pub limit: Option<i64>,
    /// Sent is the number of outbound messages.
    pub sent: i64,
    /// Received is the number of inbound messages.
    pub received: i64,
    /// ResetsAt is the daily counter reset timestamp, when present.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub resets_at: String,
}
/// Email usage counters for the current day and month.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct AccountUsageEmails {
    /// Daily reports the current day’s counters.
    pub daily: UsageCounters,
    /// Monthly reports the current billing period’s counters.
    pub monthly: UsageCounters,
}
/// Contains daily and monthly email usage.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct AccountUsage {
    /// Emails contains counters for both periods.
    pub emails: AccountUsageEmails,
}
/// Contains aggregate measures and dimensional rows.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct EmailMetrics {
    /// StartDate is the effective beginning of the range.
    pub start_date: String,
    /// EndDate is the effective end of the range.
    pub end_date: String,
    /// Metrics lists returned measure names.
    pub metrics: Vec<String>,
    /// Dimensions lists returned groupings.
    pub dimensions: Vec<String>,
    /// Granularity is the effective period bucket size.
    pub granularity: String,
    /// Totals contains measure values for the whole range.
    #[serde(serialize_with = "serialize_totals")]
    pub totals: std::collections::BTreeMap<String, f64>,
    /// Data contains dimensional rows with provider-defined measure keys.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub data: Vec<std::collections::BTreeMap<String, serde_json::Value>>,
}
/// The getUsage query bound to a Resend connection.
pub struct GetUsageOperation(pub(crate) Arc<Client>);
impl Query for GetUsageOperation {
    type Input = GetUsageInput;
    type Output = AccountUsage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetUsage::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "getUsage",
                "defect",
                FailureKind::Validation,
                "Invalid Resend resource selection",
            );
        };
        self.0
            .read(call, &self.definition(), &path, "found", |fields| {
                decode_usage(fields, &input.period)
            })
    }
}
/// Bind getUsage to a named Resend connection and branch targets.
pub fn new_get_usage_step<I>(
    config: QueryStepConfig<I, GetUsageOperation>,
) -> Result<QueryStep<I, GetUsageOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// The getEmailMetrics query bound to a Resend connection.
pub struct GetEmailMetricsOperation(pub(crate) Arc<Client>);
impl Query for GetEmailMetricsOperation {
    type Input = GetEmailMetricsInput;
    type Output = EmailMetrics;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetEmailMetrics::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return failed(
                "getEmailMetrics",
                "defect",
                FailureKind::Validation,
                "Invalid Resend resource selection",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &path,
            "found",
            decode_email_metrics,
        )
    }
}
/// Bind getEmailMetrics to a named Resend connection and branch targets.
pub fn new_get_email_metrics_step<I>(
    config: QueryStepConfig<I, GetEmailMetricsOperation>,
) -> Result<QueryStep<I, GetEmailMetricsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

use crate::{contact_property_queries::untyped_json, resource_query_parameters};
use std::collections::BTreeMap;
use std::sync::LazyLock;

impl GetUsageInput {
    fn route(&self) -> Option<String> {
        matches!(self.period.as_str(), "" | "all" | "daily" | "monthly")
            .then(|| "/usage".to_owned())
    }
}
fn decode_usage(fields: &ProviderFields, period: &str) -> Option<AccountUsage> {
    if fields.value_or_default::<String>("object")? != "usage" {
        return None;
    }
    let emails = fields.value_or_default::<ProviderFields>("emails")?;
    let daily = counters(&emails.value_or_default("daily")?)?;
    let monthly = counters(&emails.value_or_default("monthly")?)?;
    Some(AccountUsage {
        emails: AccountUsageEmails {
            daily: if period == "monthly" {
                Default::default()
            } else {
                daily
            },
            monthly: if period == "daily" {
                Default::default()
            } else {
                monthly
            },
        },
    })
}
fn counters(fields: &ProviderFields) -> Option<UsageCounters> {
    Some(UsageCounters {
        used: fields.integer("used")?,
        limit: fields.optional("limit").ok()?,
        sent: fields.integer("sent")?,
        received: fields.integer("received")?,
        resets_at: fields.value_or_default("resets_at")?,
    })
}
impl GetEmailMetricsInput {
    fn route(&self) -> Option<String> {
        if !report_date(&self.start_date) || !report_date(&self.end_date) {
            return None;
        }
        if !matches!(self.timezone.as_str(), "" | "Local" | "UTC")
            && self.timezone.parse::<chrono_tz::Tz>().is_err()
        {
            return None;
        }
        if !matches!(
            self.granularity.as_str(),
            "" | "hourly" | "daily" | "weekly" | "monthly"
        ) || self.metrics.iter().any(|name| {
            !matches!(
                name.as_str(),
                "received"
                    | "delivered"
                    | "complained"
                    | "suppressed"
                    | "bounced"
                    | "bounced_transient"
                    | "bounced_permanent"
                    | "bounced_undetermined"
                    | "opened"
                    | "clicked"
                    | "unsubscribed"
                    | "delivery_delayed"
                    | "failed"
                    | "sent"
                    | "unique_opened"
                    | "unique_clicked"
                    | "delivery_rate"
                    | "open_rate"
                    | "click_rate"
                    | "bounce_rate"
                    | "complaint_rate"
                    | "unsubscribe_rate"
            )
        }) || self
            .dimensions
            .iter()
            .any(|name| !matches!(name.as_str(), "period" | "domain" | "email" | "broadcast"))
        {
            return None;
        }
        if (self.dimensions.iter().any(|group| group == "email") || !self.email_ids.is_empty())
            && (self.dimensions.iter().any(|group| group == "broadcast")
                || !self.broadcast_ids.is_empty())
        {
            return None;
        }
        let mut values = BTreeMap::from([
            ("start_date", self.start_date.clone()),
            ("end_date", self.end_date.clone()),
            ("timezone", self.timezone.clone()),
            ("granularity", self.granularity.clone()),
            ("metrics", self.metrics.join(",")),
            ("dimensions", self.dimensions.join(",")),
        ]);
        for (name, ids) in [
            ("domain_id", &self.domain_ids),
            ("email_id", &self.email_ids),
            ("broadcast_id", &self.broadcast_ids),
        ] {
            if ids.len() > 100
                || ids
                    .iter()
                    .any(|id| id.trim().is_empty() || id.contains(','))
            {
                return None;
            }
            values.insert(name, ids.join(","));
        }
        Some(resource_query_parameters::append(
            "/emails/metrics".to_owned(),
            values,
        ))
    }
}
fn report_date(value: &str) -> bool {
    if value.is_empty() {
        return true;
    }
    static DATE: LazyLock<regex::Regex> = LazyLock::new(|| {
        regex::Regex::new(r"^([0-9]{4})-([0-9]{2})-([0-9]{2})(?:T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2})))?\z").expect("valid ISO date pattern")
    });
    let Some(date) = DATE.captures(value) else {
        return false;
    };
    let part = |index: usize| {
        date.get(index).map_or(0, |n| {
            n.as_str().parse::<u32>().expect("matched decimal digits")
        })
    };
    let year = part(1);
    let days = match part(2) {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 if year.is_multiple_of(4) && (!year.is_multiple_of(100) || year.is_multiple_of(400)) => {
            29
        }
        2 => 28,
        _ => 0,
    };
    (1..=days).contains(&part(3))
        && part(4) < 24
        && part(5) < 60
        && part(6) < 60
        && part(7) <= 24
        && part(8) <= 60
}
fn decode_email_metrics(fields: &ProviderFields) -> Option<EmailMetrics> {
    let start_date = fields.value_or_default::<String>("start_date")?;
    let end_date = fields.value_or_default::<String>("end_date")?;
    if start_date.is_empty() || end_date.is_empty() {
        return None;
    }
    let totals = fields
        .optional::<BTreeMap<String, Option<f64>>>("totals")
        .ok()??
        .into_iter()
        .map(|(name, n)| (name, n.unwrap_or_default()))
        .collect();
    let names = |key| {
        Some(
            fields
                .value_or_default::<Vec<Option<String>>>(key)?
                .into_iter()
                .map(Option::unwrap_or_default)
                .collect(),
        )
    };
    let rows =
        fields.value_or_default::<Vec<Option<BTreeMap<String, serde_json::Value>>>>("data")?;
    let data = rows
        .into_iter()
        .map(|row| {
            row.unwrap_or_default()
                .into_iter()
                .map(|(key, v)| Some((key, untyped_json(v)?)))
                .collect()
        })
        .collect::<Option<_>>()?;
    Some(EmailMetrics {
        start_date,
        end_date,
        metrics: names("metrics")?,
        dimensions: names("dimensions")?,
        granularity: fields.value_or_default("granularity")?,
        totals,
        data,
    })
}
fn serialize_totals<S: serde::Serializer>(
    values: &BTreeMap<String, f64>,
    target: S,
) -> Result<S::Ok, S::Error> {
    use serde::ser::SerializeMap;
    let mut map = target.serialize_map(Some(values.len()))?;
    for (key, number) in values {
        let value = serde_json::Number::from_f64(*number)
            .and_then(|n| untyped_json(serde_json::Value::Number(n)))
            .ok_or_else(|| serde::ser::Error::custom("invalid metric total"))?;
        map.serialize_entry(key, &value)?;
    }
    map.end()
}
