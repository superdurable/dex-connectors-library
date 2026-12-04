// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select Tianyancha company profile for this query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetCompanyProfileInput {
    /// Company name, registration number, credit code, or provider identifier.
    pub keyword: String,
}

/// Public Tianyancha company profile returned to the Flow.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetCompanyProfileOutput {
    /// Provider company identifier.
    #[serde(rename = "companyID")]
    pub company_id: i64,
    /// Registered company name.
    pub name: String,
    /// Company registration status.
    pub registration_status: String,
    /// Unified social credit code.
    pub credit_code: String,
    /// Industry classification.
    pub industry: String,
    /// Registered capital including currency.
    pub registered_capital: String,
    /// Registered organization type.
    pub company_type: String,
}
