// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Historical day to inspect.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct GetDailyPushReportInput {
    /// Date before today in UTC+8, formatted YYYY-MM-DD.
    #[serde(rename = "date")]
    pub date: String,
}
/// Daily aggregate counts returned by Getui.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct GetDailyPushReportOutput {
    /// Requested YYYY-MM-DD date.
    #[serde(rename = "date")]
    pub date: String,
    /// Number of push requests.
    #[serde(rename = "requestCount")]
    pub request_count: i64,
    /// Number eligible for delivery.
    #[serde(rename = "eligibleMessageCount")]
    pub eligible_message_count: i64,
    /// Number sent.
    #[serde(rename = "sentCount")]
    pub sent_count: i64,
    /// Number received.
    #[serde(rename = "receivedCount")]
    pub received_count: i64,
    /// Number displayed, or -1 when unavailable.
    #[serde(rename = "displayedCount")]
    pub displayed_count: i64,
    /// Number clicked.
    #[serde(rename = "clickedCount")]
    pub clicked_count: i64,
}
