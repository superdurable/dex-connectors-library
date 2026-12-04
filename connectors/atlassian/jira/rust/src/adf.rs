// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::Deserialize;
use serde_json::Value;
use std::collections::BTreeMap;

const MAXIMUM_CHARACTERS: usize = 32767;
const MAXIMUM_DEPTH: usize = 48;

#[derive(Deserialize)]
struct Node {
    #[serde(default, rename = "type")]
    kind: Option<String>,
    text: Option<String>,
    attrs: Option<BTreeMap<String, Value>>,
    content: Option<Vec<Node>>,
}

#[derive(Default)]
struct Writer {
    result: String,
    characters: usize,
    truncated: bool,
}

pub(crate) fn plain_text(value: Option<Value>) -> Option<(String, bool)> {
    let mut writer = Writer::default();
    match value {
        None | Some(Value::Null) => {}
        Some(Value::String(text)) => writer.write(&text),
        Some(document @ Value::Object(_)) => {
            let document: Node = serde_json::from_value(document).ok()?;
            writer.blocks(document.children(), "\n\n", 0);
            writer
                .result
                .truncate(writer.result.trim_end_matches('\n').len());
        }
        Some(_) => return None,
    }
    Some((writer.result, writer.truncated))
}

impl Node {
    fn children(&self) -> &[Node] {
        self.content.as_deref().unwrap_or_default()
    }

    fn attribute(&self, key: &str) -> &str {
        self.attrs
            .as_ref()
            .and_then(|attributes| attributes.get(key))
            .and_then(Value::as_str)
            .unwrap_or_default()
    }
}

impl Writer {
    fn blocks(&mut self, nodes: &[Node], separator: &str, depth: usize) {
        for (index, node) in nodes.iter().enumerate() {
            if self.truncated {
                break;
            }
            if index != 0 {
                self.write(separator);
            }
            self.node(node, depth + 1);
        }
    }

    fn node(&mut self, node: &Node, depth: usize) {
        if depth > MAXIMUM_DEPTH || self.truncated {
            return;
        }
        match node.kind.as_deref().unwrap_or_default() {
            "text" => self.write(node.text.as_deref().unwrap_or_default()),
            "hardBreak" => self.write("\n"),
            "mention" | "emoji" | "status" => self.write(node.attribute("text")),
            "inlineCard" | "blockCard" | "embedCard" => self.write(node.attribute("url")),
            "rule" => self.write("---"),
            "paragraph" | "heading" | "codeBlock" => self.blocks(node.children(), "", depth),
            "bulletList" | "orderedList" => {
                for (index, item) in node.children().iter().enumerate() {
                    if self.truncated {
                        break;
                    }
                    if index != 0 {
                        self.write("\n");
                    }
                    self.write("- ");
                    self.blocks(item.children(), "\n", depth);
                }
            }
            "tableRow" => self.blocks(node.children(), " | ", depth),
            "media" | "mediaSingle" | "mediaGroup" | "mediaInline" => {}
            _ => self.blocks(node.children(), "\n", depth),
        }
    }

    fn write(&mut self, text: &str) {
        for character in text.chars() {
            if self.characters == MAXIMUM_CHARACTERS {
                self.truncated = true;
                break;
            }
            self.result.push(character);
            self.characters += 1;
        }
    }
}

pub(crate) fn document_from_text(text: &str, field: &str, required: bool) -> Result<Value, String> {
    use regex::Regex;
    use serde_json::json;
    use std::sync::LazyLock;

    static PARAGRAPH_SEPARATOR: LazyLock<Regex> =
        LazyLock::new(|| Regex::new(r"\n[ \t]*\n+").unwrap());

    if required && text.trim().is_empty() {
        return Err(format!("Jira {field} is required"));
    }
    if text.chars().count() > MAXIMUM_CHARACTERS {
        return Err(format!("Jira {field} cannot exceed 32767 characters"));
    }
    if text
        .chars()
        .any(|character| character < ' ' && !matches!(character, '\n' | '\r' | '\t'))
    {
        return Err(format!("Jira {field} cannot contain control characters"));
    }
    let lines = text.replace("\r\n", "\n").replace('\r', "\n");
    let paragraphs: Vec<_> = PARAGRAPH_SEPARATOR
        .split(lines.trim_matches('\n'))
        .filter(|paragraph| !paragraph.is_empty())
        .map(|paragraph| {
            let mut nodes = Vec::new();
            for (index, line) in paragraph.split('\n').enumerate() {
                if index != 0 {
                    nodes.push(json!({"type": "hardBreak"}));
                }
                if !line.is_empty() {
                    nodes.push(json!({"type": "text", "text": line}));
                }
            }
            json!({"type": "paragraph", "content": nodes})
        })
        .collect();
    Ok(json!({"type": "doc", "version": 1, "content": paragraphs}))
}
