// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

/// Select one page of shared Notion pages or data sources by title.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchInput {
    /// Title text. Blank lists shared pages and data sources.
    pub query: String,
    /// Filter by `page` or `data_source`. Blank allows both.
    pub object_type: String,
    /// Sort by last edit time using `ascending` or `descending`. Blank uses relevance.
    pub sort_direction: String,
    /// Results per request from 1 to 100. Zero uses 20.
    pub page_size: i64,
    /// Cursor returned by a preceding search with the same filters.
    pub start_cursor: String,
}

/// Search matches in Notion's order and the cursor for the next page.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchOutput {
    /// Shared pages or data sources returned by Notion.
    pub matches: Vec<SearchMatch>,
    /// Cursor continuation when another page exists.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
    /// Whether the provider reports another page.
    pub has_more: bool,
}

/// One titled Notion page or data source.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchMatch {
    /// The provider object type, `page` or `data_source`.
    pub object_type: String,
    /// Canonical Notion object ID.
    pub id: String,
    /// Plain-text title.
    pub title: String,
    /// Provider web link when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub url: String,
    /// The containing object.
    pub parent: Parent,
    /// Last edit time as an RFC 3339 string when provided.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub last_edited_time: String,
    /// Whether the object is in the trash.
    pub in_trash: bool,
}

/// The provider object that contains a Notion page or data source.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Parent {
    /// Kind of parent, such as `page_id`, `data_source_id`, or `workspace`.
    #[serde(rename = "type")]
    pub kind: String,
    /// Parent ID when the kind has one.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub id: String,
    /// Containing database ID when Notion supplies it for a data source.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub database_id: String,
}

/// Select one page and the bounds for rendering its contents.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetPageInput {
    /// Dashed or compact page ID, or an HTTPS Notion page link.
    pub page_id: String,
    /// Read metadata and properties without loading blocks.
    pub skip_content: bool,
    /// Top-level blocks to read from 1 to 500. Zero uses 100.
    pub max_blocks: i64,
    /// Maximum Unicode characters in the rendered text from 1 to 100,000. Zero uses 20,000.
    pub max_text_characters: i64,
}

/// One page with its metadata and bounded content.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default)]
pub struct GetPageOutput {
    /// Metadata and property values.
    pub page: Page,
    /// Top-level block rendering. Empty when content is skipped.
    pub content: PageContent,
}

/// A Notion page with its visible properties.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Page {
    /// Stable page ID.
    pub id: String,
    /// Provider web link when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub url: String,
    /// Plain-text title.
    pub title: String,
    /// The containing object.
    pub parent: Parent,
    /// When the page was created, as RFC 3339 when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub created_time: String,
    /// When the page was edited, as RFC 3339 when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub last_edited_time: String,
    /// Whether the page is in the trash.
    pub in_trash: bool,
    /// Whether the page is archived.
    pub archived: bool,
    /// The properties visible to the connection, indexed by name.
    pub properties: BTreeMap<String, PageProperty>,
}

/// Bounded plain-text rendering of a page's top-level blocks.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PageContent {
    /// Rendered text, one line per rendered block.
    pub text: String,
    /// Count of top-level blocks read.
    pub block_count: usize,
    /// Whether another top-level page remained after reaching the block bound.
    pub has_more_blocks: bool,
    /// Whether the text exceeded the character bound.
    pub text_truncated: bool,
    /// Count of returned blocks that contain nested content.
    pub nested_block_count: usize,
    /// Count of blocks with no text rendering.
    pub skipped_block_count: usize,
}

/// Typed projection of one Notion property and its plain-text representation.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PageProperty {
    /// Provider property ID.
    pub id: String,
    /// Provider property type.
    #[serde(rename = "type")]
    pub kind: String,
    /// Plain-text representation.
    pub plain_text: String,
    /// Whether Notion or the connector omitted entries.
    #[serde(skip_serializing_if = "is_false")]
    pub truncated: bool,
    /// Text or calculated text value.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub text: String,
    /// Numeric value, including calculated numbers.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub number: Option<f64>,
    /// Boolean value, including calculated booleans.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub checkbox: Option<bool>,
    /// One selected option name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub option: String,
    /// Names of the selected options.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub options: Vec<String>,
    /// Date or date range.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub date: Option<DateRange>,
    /// URL value.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub url: String,
    /// Email address value.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub email: String,
    /// Phone number value.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub phone_number: String,
    /// Related Notion user IDs.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub user_ids: Vec<String>,
    /// Related Notion page IDs.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub page_ids: Vec<String>,
}

/// A date, date-time, or closed range returned by Notion.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DateRange {
    /// Date or date-time at the start of the range.
    pub start: String,
    /// Optional date or date-time at the end of the range.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub end: String,
    /// Optional time zone identifier.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub time_zone: String,
}

fn is_false(value: &bool) -> bool {
    !*value
}
