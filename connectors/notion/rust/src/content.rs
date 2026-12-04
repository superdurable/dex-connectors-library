// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    PageContent,
    client::{OperationFailure, ProviderSession},
    records::{RichText, cursor, from_null, plain_text},
};
use dex_connectors_sdk::Receipt;
use serde::Deserialize;
use serde_json::Value;
use std::collections::{BTreeMap, HashSet};

pub(crate) fn read_content(
    session: &ProviderSession<'_>,
    receipt: &Receipt,
    page_id: &str,
    max_blocks: usize,
    max_characters: usize,
) -> Result<PageContent, OperationFailure> {
    let path = format!("/blocks/{page_id}/children");
    let mut renderer = Renderer {
        content: PageContent::default(),
        remaining: max_characters,
        list_number: 0,
        has_line: false,
    };
    let mut saved_cursor = String::new();
    let mut seen = HashSet::new();
    loop {
        let page_size = 100.min(max_blocks - renderer.content.block_count);
        let mut parameters = vec![("page_size", page_size.to_string())];
        if !saved_cursor.is_empty() {
            parameters.push(("start_cursor", saved_cursor));
        }
        let response = session.exchange("GET", &path, parameters, None)?;
        let page: Option<BlockPage> = serde_json::from_slice(&response.body)
            .map_err(|_| OperationFailure::malformed(receipt.clone()))?;
        let page = page.unwrap_or_default();
        if page.results.len() > page_size {
            return Err(OperationFailure::malformed(receipt.clone()));
        }
        for block in page.results {
            renderer.render(block.unwrap_or_default());
        }
        let next = page.next_cursor.unwrap_or_default();
        if !page.has_more || next.is_empty() {
            break;
        }
        if renderer.content.block_count >= max_blocks {
            renderer.content.has_more_blocks = true;
            break;
        }
        saved_cursor = cursor(&next)
            .ok_or_else(|| OperationFailure::malformed(receipt.clone()))?
            .to_owned();
        if !seen.insert(saved_cursor.clone()) {
            return Err(OperationFailure::malformed(receipt.clone()));
        }
    }
    Ok(renderer.content)
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct BlockPage {
    #[serde(deserialize_with = "from_null")]
    results: Vec<Option<Block>>,
    #[serde(deserialize_with = "from_null")]
    has_more: bool,
    next_cursor: Option<String>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct Block {
    #[serde(rename = "type", deserialize_with = "from_null")]
    kind: String,
    #[serde(rename = "object", deserialize_with = "from_null")]
    _object: String,
    #[serde(rename = "id", deserialize_with = "from_null")]
    _id: String,
    #[serde(deserialize_with = "from_null")]
    has_children: bool,
    #[serde(flatten)]
    data: BTreeMap<String, Value>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct BlockText {
    #[serde(deserialize_with = "from_null")]
    rich_text: Vec<RichText>,
    checked: Option<bool>,
    #[serde(deserialize_with = "from_null")]
    title: String,
    #[serde(deserialize_with = "from_null")]
    expression: String,
    #[serde(deserialize_with = "from_null")]
    url: String,
    #[serde(deserialize_with = "from_null")]
    caption: Vec<RichText>,
    #[serde(deserialize_with = "from_null")]
    cells: Vec<Option<Vec<RichText>>>,
}

struct Renderer {
    content: PageContent,
    remaining: usize,
    list_number: usize,
    has_line: bool,
}

impl Renderer {
    fn render(&mut self, mut block: Block) {
        self.content.block_count += 1;
        self.content.nested_block_count += usize::from(block.has_children);
        if block.kind != "numbered_list_item" {
            self.list_number = 0;
        }
        let contents = block
            .data
            .remove(&block.kind)
            .and_then(|value| serde_json::from_value::<Option<BlockText>>(value).ok())
            .map(Option::unwrap_or_default);
        if let Some(line) = contents.and_then(|contents| self.line(&block.kind, contents)) {
            self.append(&line);
        } else {
            self.content.skipped_block_count += 1;
        }
    }

    fn line(&mut self, kind: &str, block: BlockText) -> Option<String> {
        let text = plain_text(block.rich_text);
        Some(match kind {
            "paragraph" | "heading_1" | "heading_2" | "heading_3" | "heading_4" | "quote"
            | "callout" | "toggle" | "code" | "template" => text,
            "bulleted_list_item" => format!("- {text}"),
            "numbered_list_item" => {
                self.list_number += 1;
                format!("{}. {text}", self.list_number)
            }
            "to_do" => format!(
                "[{}] {text}",
                if block.checked == Some(true) {
                    "x"
                } else {
                    " "
                }
            ),
            "child_page" | "child_database" if !block.title.is_empty() => block.title,
            "equation" if !block.expression.is_empty() => block.expression,
            "bookmark" | "embed" | "link_preview" if !block.url.is_empty() => block.url,
            "table_row" if !block.cells.is_empty() => block
                .cells
                .into_iter()
                .map(|text| plain_text(text.unwrap_or_default()))
                .collect::<Vec<_>>()
                .join(" | "),
            "image" | "video" | "file" | "pdf" | "audio" => {
                let caption = plain_text(block.caption);
                if caption.is_empty() {
                    return None;
                }
                caption
            }
            _ => return None,
        })
    }

    fn append(&mut self, line: &str) {
        if self.content.text_truncated {
            return;
        }
        let separator = usize::from(self.has_line);
        let available = self.remaining.saturating_sub(separator);
        let line_length = line.chars().count();
        self.content.text_truncated = separator > self.remaining || line_length > available;
        if self.content.text_truncated && available == 0 {
            return;
        }
        if self.has_line {
            self.content.text.push('\n');
        }
        self.content.text.extend(line.chars().take(available));
        self.remaining -= separator + line_length.min(available);
        self.has_line = true;
    }
}
