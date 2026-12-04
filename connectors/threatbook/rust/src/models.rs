// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Inbound IPv4 or IPv6 address to check.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CheckIPReputationInput {
    /// A single IP literal from an inbound event.
    pub ip_address: String,
}
/// Provider verdict and bounded threat labels.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CheckIPReputationOutput {
    /// Provider's inbound-risk verdict.
    pub is_malicious: bool,
    /// Confidence level, when supplied.
    pub confidence_level: String,
    /// Severity level, when supplied.
    pub severity: String,
    /// At most twenty threat-type labels.
    pub judgments: Vec<String>,
}
