// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{models::*, provider_fields::ProviderFields};
use serde::de::DeserializeOwned;
use std::{collections::BTreeMap, net::IpAddr};

fn data(body: &[u8]) -> Option<ProviderFields> {
    serde_json::from_str(&String::from_utf8_lossy(body)).ok()
}
fn field<T: DeserializeOwned>(row: &ProviderFields, key: &str) -> Option<Option<T>> {
    match row.0.get(key) {
        None => Some(None),
        Some(raw) => serde_json::from_str(raw.get()).ok(),
    }
}
pub(super) fn customers(body: &[u8], email: &str) -> Option<CustomerLookupPage> {
    let rows: Vec<ProviderFields> = field(&data(body)?, "results")??;
    let mut customer_ids = Vec::with_capacity(rows.len());
    for row in rows {
        let id: String = field(&row, "cio_id")??;
        if id.is_empty() {
            return None;
        }
        customer_ids.push(id);
    }
    Some(CustomerLookupPage {
        email: email.to_owned(),
        customer_ids,
    })
}
fn campaign(row: ProviderFields) -> Option<CampaignSummary> {
    let id = field(&row, "id")??;
    let name: String = field(&row, "name")??;
    if id <= 0 || name.trim().is_empty() {
        return None;
    }
    Some(CampaignSummary {
        id,
        name,
        active: field(&row, "active")?.unwrap_or_default(),
        state: field(&row, "state")?.unwrap_or_default(),
    })
}
pub(super) fn get_campaign(body: &[u8]) -> Option<CampaignSummary> {
    campaign(field(&data(body)?, "campaign")??)
}
pub(super) fn campaigns(body: &[u8]) -> Option<CampaignsPage> {
    let rows: Vec<ProviderFields> = field(&data(body)?, "campaigns")??;
    Some(CampaignsPage {
        campaigns: rows.into_iter().map(campaign).collect::<Option<_>>()?,
    })
}
pub(super) fn metrics(body: &[u8], campaign_id: i64) -> Option<CampaignMetrics> {
    let metric = field(&data(body)?, "metric")??;
    let wire: BTreeMap<String, Vec<Option<i64>>> = field(&metric, "series")??;
    let mut series = BTreeMap::new();
    for (name, counts) in wire {
        if name.is_empty() || counts.iter().flatten().any(|v| *v < 0) {
            return None;
        }
        series.insert(
            name,
            counts.into_iter().map(Option::unwrap_or_default).collect(),
        );
    }
    Some(CampaignMetrics {
        campaign_id,
        series,
    })
}
pub(super) fn metrics_path(input: &GetCampaignMetricsInput) -> Option<String> {
    if input.campaign_id <= 0
        || input.start_unix <= 0
        || input.end_unix <= input.start_unix
        || input.end_unix - input.start_unix > 10 * 366 * 86400
        || !matches!(
            input.resolution.as_str(),
            "hours" | "days" | "weeks" | "months"
        )
    {
        return None;
    }
    Some(format!(
        "/v1/campaigns/{}/metrics?end={}&res={}&start={}&version=2",
        input.campaign_id, input.end_unix, input.resolution, input.start_unix
    ))
}
pub(super) fn valid_email(value: &str) -> bool {
    if value.len() > 320 || value.trim() != value {
        return false;
    }
    let Some((local, domain)) = value.split_once('@') else {
        return false;
    };
    fn dot_atom(text: &str) -> bool {
        text.split('.').all(|part| {
            !part.is_empty()
                && part.chars().all(|ch| {
                    !ch.is_ascii()
                        || ch.is_ascii_alphanumeric()
                        || "!#$%&'*+/=?^_`{|}~-".contains(ch)
                })
        })
    }
    dot_atom(local)
        && (dot_atom(domain)
            || domain
                .strip_prefix('[')
                .and_then(|s| s.strip_suffix(']'))
                .is_some_and(|literal| literal.parse::<IpAddr>().is_ok()))
}
