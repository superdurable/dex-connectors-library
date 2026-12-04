// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// GetCustomersByEmailInput identifies an exact non-secret customer email address.
#[derive(Debug, Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct GetCustomersByEmailInput {
    /// Email is the complete email address shown on the Customer.io People page.
    #[serde(rename = "email")]
    pub email: String,
}

/// GetCampaignInput identifies an automation by its positive ID.
#[derive(Debug, Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct GetCampaignInput {
    /// CampaignID is the integer shown in the automation URL.
    #[serde(rename = "campaignId")]
    pub campaign_id: i64,
}

/// ListCampaignsInput requests the workspace's automations.
#[derive(Debug, Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct ListCampaignsInput {}

/// GetCampaignMetricsInput selects a UTC metrics window and increment.
#[derive(Debug, Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct GetCampaignMetricsInput {
    /// CampaignID is the positive automation ID.
    #[serde(rename = "campaignId")]
    pub campaign_id: i64,
    /// StartUnix is the inclusive UTC start time in Unix seconds.
    #[serde(rename = "startUnix")]
    pub start_unix: i64,
    /// EndUnix is the UTC end time in Unix seconds.
    #[serde(rename = "endUnix")]
    pub end_unix: i64,
    /// Resolution is hours, days, weeks, or months.
    #[serde(rename = "resolution")]
    pub resolution: String,
}

/// CampaignSummary contains the stable public identity and status of one automation.
#[derive(Debug, Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct CampaignSummary {
    /// ID is the Customer.io campaign ID.
    #[serde(rename = "id")]
    pub id: i64,
    /// Name is the automation name.
    #[serde(rename = "name")]
    pub name: String,
    /// Active indicates that the automation is enabled.
    #[serde(rename = "active")]
    pub active: bool,
    /// State is the provider's automation lifecycle state.
    #[serde(rename = "state")]
    pub state: String,
}

/// CampaignsPage contains all automations returned by the App API.
#[derive(Debug, Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct CampaignsPage {
    /// Campaigns are the returned automations in provider order.
    #[serde(rename = "campaigns")]
    pub campaigns: Vec<CampaignSummary>,
}

/// CampaignMetrics contains the provider's numeric series for one campaign.
#[derive(Debug, Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct CampaignMetrics {
    /// CampaignID identifies the requested automation.
    #[serde(rename = "campaignId")]
    pub campaign_id: i64,
    /// Series maps provider metric names to counts in the requested increments.
    #[serde(rename = "series")]
    pub series: std::collections::BTreeMap<String, Vec<i64>>,
}

/// CustomerLookupPage contains Customer.io profile IDs matching an email.
#[derive(Debug, Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct CustomerLookupPage {
    /// Email is the address supplied to Customer.io.
    #[serde(rename = "email")]
    pub email: String,
    /// CustomerIDs are the matching cio_id values in provider order.
    #[serde(rename = "customerIDs")]
    pub customer_ids: Vec<String>,
}
