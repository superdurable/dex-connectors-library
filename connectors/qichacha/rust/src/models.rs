// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Input for the GetEnterpriseBasicDetails Query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetEnterpriseBasicDetailsInput {
    /// Exact enterprise name or unified social credit code.
    pub keyword: String,
}

/// Output for the GetEnterpriseBasicDetails Query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetEnterpriseBasicDetailsOutput {
    /// Registered enterprise name.
    pub name: String,
    /// Unified social credit code when available.
    pub credit_code: String,
    /// Provider registration status.
    pub registration_status: String,
}
