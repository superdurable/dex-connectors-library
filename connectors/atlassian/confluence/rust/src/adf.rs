// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::document::*;
use serde::Deserialize;
use serde_json::{Map, Value};

#[derive(Default, Deserialize)]
#[serde(default)]
struct Node {
    #[serde(rename = "type")]
    kind: Option<String>,
    text: Option<String>,
    attrs: Option<Map<String, Value>>,
    marks: Option<Vec<Mark>>,
    content: Option<Vec<Node>>,
}

#[derive(Deserialize)]
struct Mark {
    #[serde(rename = "type")]
    kind: Option<String>,
    attrs: Option<Map<String, Value>>,
}

pub(crate) fn parse_adf(value: &str) -> Option<Vec<Block>> {
    if value.trim().is_empty() {
        return Some(Vec::new());
    }
    let document: Node = serde_json::from_str(value).ok()?;
    (document.kind() == "doc").then(|| blocks(document.children(), 0))
}

fn blocks(nodes: &[Node], depth: usize) -> Vec<Block> {
    let mut result = Vec::new();
    let mut pending = Vec::new();
    for node in nodes {
        if matches!(
            node.kind(),
            "text"
                | "hardBreak"
                | "mention"
                | "status"
                | "emoji"
                | "inlineCard"
                | "date"
                | "placeholder"
                | "inlineExtension"
                | "mediaInline"
        ) {
            append_inline(&mut pending, node);
        } else {
            paragraph(&mut result, std::mem::take(&mut pending));
            append_block(&mut result, node, depth + 1);
        }
    }
    paragraph(&mut result, pending);
    result
}

fn append_block(out: &mut Vec<Block>, node: &Node, depth: usize) {
    if depth > MAX_DEPTH {
        return;
    }
    let children = node.children();
    let block = match node.kind() {
        "paragraph" => return paragraph(out, inlines(children)),
        "heading" => Block::Heading(node.number("level"), trim_edges(inlines(children))),
        "bulletList" | "orderedList" | "taskList" | "decisionList" => {
            let kind = match node.kind() {
                "orderedList" => ListKind::Ordered(node.number("order")),
                "taskList" => ListKind::Task,
                _ => ListKind::Bullet,
            };
            let items = children
                .iter()
                .map(|item| {
                    let blocks = if matches!(item.kind(), "taskItem" | "decisionItem") {
                        let mut output = Vec::new();
                        paragraph(&mut output, inlines(item.children()));
                        output
                    } else {
                        blocks(item.children(), depth)
                    };
                    ListItem {
                        blocks,
                        done: item.attribute("state") == "DONE",
                    }
                })
                .collect();
            Block::List(kind, items)
        }
        "blockquote" | "panel" => Block::Quote(blocks(children, depth)),
        "codeBlock" => Block::Code {
            language: fence_language(node.attribute("language")),
            text: children
                .iter()
                .map(|child| child.text.as_deref().unwrap_or(""))
                .collect(),
        },
        "rule" => Block::Rule,
        "table" => Block::Table(
            children
                .iter()
                .filter(|row| row.kind() == "tableRow")
                .map(|row| {
                    row.children()
                        .iter()
                        .map(|cell| flatten_cell(blocks(cell.children(), depth)))
                        .collect()
                })
                .collect(),
        ),
        "expand" | "nestedExpand" => {
            let title = node.attribute("title").trim();
            paragraph(
                out,
                vec![Inline::Text(
                    title.into(),
                    Style {
                        strong: true,
                        ..Style::default()
                    },
                )],
            );
            return out.extend(blocks(children, depth));
        }
        "blockCard" | "embedCard" => {
            let href = safe_href(node.attribute("url"));
            if href.is_empty() {
                return;
            }
            Block::Paragraph(vec![Inline::Text(
                href.clone(),
                Style {
                    href,
                    ..Style::default()
                },
            )])
        }
        "mediaSingle" | "mediaGroup" | "media" | "extension" => return,
        _ => return out.extend(blocks(children, depth)),
    };
    out.push(block);
}

fn inlines(nodes: &[Node]) -> Vec<Inline> {
    let mut result = Vec::new();
    for node in nodes {
        append_inline(&mut result, node);
    }
    result
}

fn append_inline(out: &mut Vec<Inline>, node: &Node) {
    let mut style = Style::default();
    for mark in node.marks.as_deref().unwrap_or_default() {
        match mark.kind.as_deref().unwrap_or("") {
            "strong" => style.strong = true,
            "em" => style.emphasis = true,
            "code" => style.code = true,
            "strike" => style.strike = true,
            "link" => style.href = safe_href(attribute(mark.attrs.as_ref(), "href")),
            _ => {}
        }
    }
    let text = match node.kind() {
        "text" => node.text.as_deref().unwrap_or("").into(),
        "hardBreak" => return out.push(Inline::Break),
        "mention" | "status" => node.attribute("text").into(),
        "emoji" => {
            let text = node.attribute("text");
            if text.is_empty() {
                node.attribute("shortName").into()
            } else {
                text.into()
            }
        }
        "inlineCard" => {
            style.href = safe_href(node.attribute("url"));
            style.href.clone()
        }
        "date" => node
            .attribute("timestamp")
            .parse::<i64>()
            .ok()
            .and_then(chrono::DateTime::from_timestamp_millis)
            .map(|date| date.format("%Y-%m-%d").to_string())
            .unwrap_or_default(),
        _ => return,
    };
    append_text(out, text, &style);
}

impl Node {
    fn kind(&self) -> &str {
        self.kind.as_deref().unwrap_or("")
    }

    fn children(&self) -> &[Self] {
        self.content.as_deref().unwrap_or_default()
    }

    fn attribute(&self, name: &str) -> &str {
        attribute(self.attrs.as_ref(), name)
    }

    fn number(&self, name: &str) -> i64 {
        self.attrs
            .as_ref()
            .and_then(|attrs| attrs.get(name))
            .and_then(Value::as_f64)
            .unwrap_or(0.0) as i64
    }
}

fn attribute<'a>(attributes: Option<&'a Map<String, Value>>, name: &str) -> &'a str {
    attributes
        .and_then(|attrs| attrs.get(name))
        .and_then(Value::as_str)
        .unwrap_or("")
}
