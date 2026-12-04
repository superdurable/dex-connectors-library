// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Read the accounts belonging to the specified linked Item.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetAccountsInput {
    /// Non-secret linked Item identifier.
    pub item_id: String,
}

/// Read the Item bound to the connection.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetItemInput {}

/// Disconnect the Item bound to the connection.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct RemoveItemInput {}

/// Identity and enabled products reported by Plaid.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ItemSummary {
    /// Linked Item identifier.
    pub item_id: String,
    /// Institution identifier, omitted when unavailable.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub institution_id: String,
    /// Products in provider order.
    pub products: Vec<String>,
}

/// Account routing metadata safe to persist in Dex.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AccountSummary {
    /// Plaid account identifier.
    pub id: String,
    /// Provider account type.
    pub r#type: String,
    /// Provider subtype, empty when unavailable.
    pub subtype: String,
}

/// Accounts for the requested Item.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AccountsSnapshot {
    /// Linked Item identifier.
    pub item_id: String,
    /// Account metadata in provider order.
    pub accounts: Vec<AccountSummary>,
}

/// Confirmed disconnection of the linked Item.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ItemRemoval {
    /// True when Plaid confirms removal or that the Item was already absent.
    pub removed: bool,
}
