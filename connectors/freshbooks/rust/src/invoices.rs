// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::provider_fields::FreshBooksFields;
use serde::{Deserialize, Serialize};

/// Identifies an invoice within a FreshBooks accounting account.
#[derive(Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetInvoiceInput {
    /// Nonsecret account ID returned by the FreshBooks identity API.
    pub account_id: String,
    /// Positive numeric ID returned by the invoices API.
    pub invoice_id: i64,
}
/// Selects one page of invoices for an accounting account.
#[derive(Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListInvoicesInput {
    /// Nonsecret accounting account ID.
    pub account_id: String,
    /// One-based page, up to 10000. Zero selects the first page.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub page: i64,
}
fn is_zero(number: &i64) -> bool {
    *number == 0
}
/// Selected financial fields of an invoice, excluding client contact information.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Invoice {
    /// Owning accounting account.
    pub account_id: String,
    /// Stable invoice identifier.
    pub invoice_id: i64,
    /// Displayed invoice number, including leading zeroes.
    pub invoice_number: String,
    /// Exact decimal total as reported by FreshBooks.
    pub amount: String,
    /// Three-letter uppercase currency code.
    pub currency_code: String,
    /// Provider payment status.
    pub payment_status: String,
}
/// A provider-ordered page of invoice summaries.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct InvoicePage {
    /// Owning accounting account.
    pub account_id: String,
    /// Invoices on the requested page.
    pub invoices: Vec<Invoice>,
    /// One-based page number.
    pub page: i64,
    /// Total number of pages.
    pub page_count: i64,
    /// Total number of invoices.
    pub total: i64,
}
pub(super) fn valid_account(account: &str) -> bool {
    (1..=64).contains(&account.len())
        && account
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
}
fn decimal(text: &str) -> bool {
    let unsigned = text.strip_prefix('-').unwrap_or(text);
    let digits = |text: &str| !text.is_empty() && text.bytes().all(|b| b.is_ascii_digit());
    match unsigned.split_once('.') {
        Some((whole, fraction)) => digits(whole) && digits(fraction),
        None => digits(unsigned),
    }
}
fn invoice_fields(row: &FreshBooksFields, account: &str) -> Option<Invoice> {
    let account_id: String = row.optional("accountid").ok()??;
    let invoice_id: i64 = row.optional("invoiceid").ok()??;
    let invoice_number: String = row.optional("invoice_number").ok()??;
    let payment_status: String = row.optional("payment_status").ok()??;
    let money: FreshBooksFields = row.optional("amount").ok()??;
    let amount: String = money.optional("amount").ok()??;
    let currency_code: String = money.optional("code").ok()??;
    (account_id == account
        && invoice_id > 0
        && !invoice_number.is_empty()
        && !payment_status.is_empty()
        && decimal(&amount)
        && currency_code.len() == 3
        && currency_code.bytes().all(|b| b.is_ascii_uppercase()))
    .then_some(Invoice {
        account_id,
        invoice_id,
        invoice_number,
        payment_status,
        amount,
        currency_code,
    })
}
fn envelope(body: &[u8]) -> Option<FreshBooksFields> {
    let document: FreshBooksFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    document
        .optional::<FreshBooksFields>("response")
        .ok()??
        .optional("result")
        .ok()?
}
pub(super) fn read_invoice(body: &[u8], input: &GetInvoiceInput) -> Option<Invoice> {
    let invoice = invoice_fields(
        &envelope(body)?.optional("invoice").ok()??,
        &input.account_id,
    )?;
    (invoice.invoice_id == input.invoice_id).then_some(invoice)
}
pub(super) fn read_page(body: &[u8], account: &str, requested_page: i64) -> Option<InvoicePage> {
    let result = envelope(body)?;
    let page: i64 = result.optional("page").ok()?.unwrap_or_default();
    let page_count: i64 = result.optional("pages").ok()?.unwrap_or_default();
    let total: i64 = result.optional("total").ok()?.unwrap_or_default();
    if page != requested_page || page_count < 0 || total < 0 {
        return None;
    }
    let rows: Vec<FreshBooksFields> = result.optional("invoices").ok()??;
    let invoices = rows
        .iter()
        .map(|row| invoice_fields(row, account))
        .collect::<Option<_>>()?;
    Some(InvoicePage {
        account_id: account.into(),
        invoices,
        page,
        page_count,
        total,
    })
}
