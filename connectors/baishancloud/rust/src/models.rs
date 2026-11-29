// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// CDN domain to look up.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct DescribeDomainInput {
    /// CDN domain name.
    pub domain: String,
}
/// CDN domain details.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct DomainDetail {
    /// Provider domain identifier.
    pub id: String,
    /// CDN domain name.
    pub domain: String,
    /// Acceleration service type.
    pub r#type: String,
    /// Service status.
    pub status: String,
    /// Assigned DNS alias.
    pub cname: String,
}
