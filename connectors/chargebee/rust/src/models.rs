// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Chargebee subscription status.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct SubscriptionStatus {
    /// Chargebee resource identifier.
    pub id: String,
    /// Billing currency code.
    pub currency_code: String,
    /// Status reported by the site.
    pub status: String,
}

/// Chargebee customer identity.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct CustomerIdentity {
    /// Chargebee resource identifier.
    pub id: String,
    /// Customer email, omitted when unavailable.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub email: String,
}

/// Chargebee invoice status.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct InvoiceStatus {
    /// Chargebee resource identifier.
    pub id: String,
    /// Status reported by the site.
    pub status: String,
    /// Billing currency code.
    pub currency_code: String,
    /// Signed invoice total in the currency’s smallest unit.
    pub total: i64,
}

/// Chargebee event summary.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct EventSummary {
    /// Chargebee resource identifier.
    pub id: String,
    /// Chargebee event type.
    pub event_type: String,
    /// Event timestamp in Unix seconds.
    pub occurred_at: i64,
}

/// GetSubscription request parameters.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetSubscriptionInput {
    /// Site-specific subscription identifier.
    #[serde(default)]
    pub subscription_id: String,
}

/// ListSubscriptions request parameters.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListSubscriptionsInput {
    /// Requested page size, from 1 to 100. Zero uses the provider default.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Opaque pagination token. Blank starts at the first page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub offset: String,
}

/// One page of subscription metadata.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct SubscriptionPage {
    /// Returned subscription metadata in provider order.
    pub subscriptions: Vec<SubscriptionStatus>,
    /// Token for the next page, omitted on the final page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub next_offset: String,
}

/// GetCustomer request parameters.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetCustomerInput {
    /// Site-specific customer identifier.
    #[serde(default)]
    pub customer_id: String,
}

/// ListCustomers request parameters.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListCustomersInput {
    /// Requested page size, from 1 to 100. Zero uses the provider default.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Opaque pagination token. Blank starts at the first page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub offset: String,
}

/// One page of customer metadata.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct CustomerPage {
    /// Returned customer metadata in provider order.
    pub customers: Vec<CustomerIdentity>,
    /// Token for the next page, omitted on the final page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub next_offset: String,
}

/// GetInvoice request parameters.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetInvoiceInput {
    /// Site-specific invoice identifier.
    #[serde(default)]
    pub invoice_id: String,
}

/// ListInvoices request parameters.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListInvoicesInput {
    /// Requested page size, from 1 to 100. Zero uses the provider default.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Opaque pagination token. Blank starts at the first page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub offset: String,
}

/// One page of invoice metadata.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct InvoicePage {
    /// Returned invoice metadata in provider order.
    pub invoices: Vec<InvoiceStatus>,
    /// Token for the next page, omitted on the final page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub next_offset: String,
}

/// GetEvent request parameters.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetEventInput {
    /// Site-specific event identifier.
    #[serde(default)]
    pub event_id: String,
}

/// ListEvents request parameters.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListEventsInput {
    /// Requested page size, from 1 to 100. Zero uses the provider default.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Opaque pagination token. Blank starts at the first page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub offset: String,
}

/// One page of event metadata.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct EventPage {
    /// Returned event metadata in provider order.
    pub events: Vec<EventSummary>,
    /// Token for the next page, omitted on the final page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub next_offset: String,
}
fn is_zero(value: &i64) -> bool {
    *value == 0
}
