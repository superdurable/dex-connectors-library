// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Deserializer};
use std::collections::HashMap;

// Google can return explicit null for an omitted resource field.
pub(super) fn null_default<'de, D, T>(deserializer: D) -> Result<T, D::Error>
where
    D: Deserializer<'de>,
    T: Deserialize<'de> + Default,
{
    Ok(Option::<T>::deserialize(deserializer)?.unwrap_or_default())
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Document {
    #[serde(deserialize_with = "null_default")]
    pub(super) document_id: String,
    #[serde(deserialize_with = "null_default")]
    pub(super) title: String,
    #[serde(deserialize_with = "null_default")]
    pub(super) revision_id: String,
    #[serde(deserialize_with = "null_default")]
    pub(super) tabs: Vec<Tab>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Tab {
    #[serde(deserialize_with = "null_default")]
    pub(super) tab_properties: TabProperties,
    #[serde(deserialize_with = "null_default")]
    pub(super) child_tabs: Vec<Tab>,
    pub(super) document_tab: Option<DocumentTab>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct TabProperties {
    #[serde(deserialize_with = "null_default")]
    pub(super) tab_id: String,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct DocumentTab {
    #[serde(deserialize_with = "null_default")]
    pub(super) body: Content,
    #[serde(deserialize_with = "null_default")]
    pub(super) lists: HashMap<String, List>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Content {
    #[serde(deserialize_with = "null_default")]
    pub(super) content: Vec<Element>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Element {
    #[serde(deserialize_with = "null_default")]
    pub(super) start_index: i64,
    #[serde(deserialize_with = "null_default")]
    pub(super) end_index: i64,
    pub(super) paragraph: Option<Paragraph>,
    pub(super) section_break: Option<serde::de::IgnoredAny>,
    pub(super) table: Option<Table>,
    pub(super) table_of_contents: Option<Content>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Paragraph {
    #[serde(deserialize_with = "null_default")]
    pub(super) elements: Vec<Inline>,
    #[serde(deserialize_with = "null_default")]
    pub(super) paragraph_style: ParagraphStyle,
    pub(super) bullet: Option<Bullet>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct ParagraphStyle {
    #[serde(deserialize_with = "null_default")]
    pub(super) named_style_type: String,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Bullet {
    #[serde(deserialize_with = "null_default")]
    pub(super) list_id: String,
    #[serde(deserialize_with = "null_default")]
    pub(super) nesting_level: i64,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Inline {
    pub(super) text_run: Option<TextRun>,
    pub(super) person: Option<Person>,
    pub(super) rich_link: Option<RichLink>,
    pub(super) date_element: Option<DateElement>,
    pub(super) footnote_reference: Option<Footnote>,
    pub(super) horizontal_rule: Option<serde::de::IgnoredAny>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct TextRun {
    #[serde(deserialize_with = "null_default")]
    pub(super) content: String,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Person {
    #[serde(deserialize_with = "null_default")]
    pub(super) person_properties: PersonProperties,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct PersonProperties {
    #[serde(deserialize_with = "null_default")]
    pub(super) name: String,
    #[serde(deserialize_with = "null_default")]
    pub(super) email: String,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct RichLink {
    #[serde(deserialize_with = "null_default")]
    pub(super) rich_link_properties: LinkProperties,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct LinkProperties {
    #[serde(deserialize_with = "null_default")]
    pub(super) title: String,
    #[serde(deserialize_with = "null_default")]
    pub(super) uri: String,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct DateElement {
    #[serde(deserialize_with = "null_default")]
    pub(super) date_element_properties: DateProperties,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct DateProperties {
    #[serde(deserialize_with = "null_default")]
    pub(super) display_text: String,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Footnote {
    #[serde(deserialize_with = "null_default")]
    pub(super) footnote_number: String,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Table {
    #[serde(deserialize_with = "null_default")]
    pub(super) table_rows: Vec<Row>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Row {
    #[serde(deserialize_with = "null_default")]
    // Decode cells one level at a time so the renderer controls table depth.
    pub(super) table_cells: Vec<Box<serde_json::value::RawValue>>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct List {
    #[serde(deserialize_with = "null_default")]
    pub(super) list_properties: ListProperties,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct ListProperties {
    #[serde(deserialize_with = "null_default")]
    pub(super) nesting_levels: Vec<NestingLevel>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct NestingLevel {
    #[serde(deserialize_with = "null_default")]
    pub(super) glyph_type: String,
    #[serde(deserialize_with = "null_default")]
    pub(super) glyph_symbol: String,
}

impl Document {
    pub(super) fn decode(bytes: &[u8]) -> Result<Self, &'static str> {
        let document: Self =
            serde_json::from_slice(bytes).map_err(|_| "invalid document response")?;
        if !valid_id(&document.document_id, false) {
            return Err("invalid document ID");
        }
        let first = document.tabs.first().ok_or("missing document tab")?;
        if !valid_id(&first.tab_properties.tab_id, true) {
            return Err("invalid tab ID");
        }
        let content = &first
            .document_tab
            .as_ref()
            .ok_or("missing first tab body")?
            .body
            .content;
        if !content
            .last()
            .is_some_and(|element| element.paragraph.is_some() && element.end_index >= 2)
        {
            return Err("invalid final paragraph");
        }
        Ok(document)
    }
}

pub(super) fn valid_id(value: &str, tab: bool) -> bool {
    !value.is_empty()
        && value.len() <= 256
        && value
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'_' | b'-') || tab && b == b'.')
}
