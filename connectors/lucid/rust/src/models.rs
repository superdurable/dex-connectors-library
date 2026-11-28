// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select a document page.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListDocumentsInput {
    /// Opaque cursor from the previous page. Blank selects the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub page_token: String,
}

/// Look up one document.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetDocumentInput {
    /// Lucid document UUID.
    pub id: String,
}

/// Select a page of keyword matches.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchDocumentsInput {
    /// Search terms of one to 400 characters after trimming.
    pub keywords: String,
    /// Opaque cursor from the previous search page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub page_token: String,
}

/// Public identity and title of a document.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DocumentMetadata {
    /// Provider document ID.
    pub id: String,
    /// Document title.
    pub title: String,
}

/// One page of document metadata.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DocumentsPage {
    /// Document IDs and titles in provider order.
    pub documents: Vec<DocumentMetadata>,
    /// Opaque cursor, empty on the final page.
    pub next_page_token: String,
}

/// Document metadata visible to the requesting principal.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DocumentDetails {
    /// Document UUID.
    pub id: String,
    /// Document title.
    pub title: String,
    /// Lucid product that owns this document.
    pub product: String,
    /// Latest nonnegative document version.
    pub version: i64,
    /// Nonnegative number of document pages.
    pub page_count: i64,
    /// Whether the requesting principal can edit the document.
    pub can_edit: bool,
}
