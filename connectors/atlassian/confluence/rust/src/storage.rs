// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::document::*;
use quick_xml::{
    Reader,
    events::{BytesStart, Event},
};
use std::collections::BTreeMap;

const MAX_STORAGE_EVENTS: usize = 200_000;
const VOID_ELEMENTS: &[&str] = &[
    "br", "hr", "img", "col", "area", "base", "meta", "input", "wbr",
];

#[derive(Default)]
struct Node {
    name: String,
    attrs: BTreeMap<String, String>,
    children: Vec<usize>,
    text: Option<String>,
}

pub(crate) fn parse_storage(value: &str) -> Option<Vec<Block>> {
    let storage = Storage::parse(value)?;
    Some(storage.blocks(&storage.nodes[0].children, 0))
}

struct Storage {
    nodes: Vec<Node>,
}

impl Storage {
    fn parse(input: &str) -> Option<Self> {
        let mut reader = Reader::from_str(input);
        reader.config_mut().check_end_names = false;
        reader.config_mut().allow_unmatched_ends = true;
        reader.config_mut().allow_dangling_amp = true;
        let mut storage = Self {
            nodes: vec![Node::default()],
        };
        let mut parents = vec![0];
        for _ in 0..MAX_STORAGE_EVENTS {
            let parent = *parents.last()?;
            let event = reader.read_event().ok()?;
            match event {
                Event::Start(element) => {
                    let node = element_node(&element)?;
                    let is_void = VOID_ELEMENTS.contains(&node.name.as_str());
                    let index = storage.push(parent, node);
                    if !is_void {
                        parents.push(index);
                    }
                }
                Event::Empty(element) => {
                    storage.push(parent, element_node(&element)?);
                }
                Event::End(element) => {
                    let name = std::str::from_utf8(element.name().as_ref())
                        .ok()?
                        .to_ascii_lowercase();
                    if !VOID_ELEMENTS.contains(&name.as_str()) {
                        let index = parents
                            .iter()
                            .rposition(|&index| storage.nodes[index].name == name)?;
                        parents.truncate(index);
                    }
                }
                Event::Text(text) => storage.push_text(parent, &text.decode().ok()?),
                Event::CData(text) => storage.push_text(parent, &text.decode().ok()?),
                Event::GeneralRef(reference) => {
                    let name = reference.decode().ok()?;
                    let entity = format!("&{name};");
                    storage.push_text(parent, &html_escape::decode_html_entities(&entity));
                }
                Event::Eof => return Some(storage),
                _ => {}
            }
        }
        None
    }

    fn push(&mut self, parent: usize, node: Node) -> usize {
        let id = self.nodes.len();
        self.nodes[parent].children.push(id);
        self.nodes.push(node);
        id
    }

    fn push_text(&mut self, parent: usize, text: &str) {
        if let Some(id) = self.nodes[parent].children.last().copied()
            && let Some(previous) = &mut self.nodes[id].text
        {
            previous.push_str(text);
            return;
        }
        self.push(
            parent,
            Node {
                text: Some(text.into()),
                ..Node::default()
            },
        );
    }

    fn blocks(&self, nodes: &[usize], depth: usize) -> Vec<Block> {
        let mut output = Vec::new();
        let mut pending = Vec::new();
        for &id in nodes {
            let node = &self.nodes[id];
            if node.is_block() {
                paragraph(&mut output, std::mem::take(&mut pending));
                self.append_block(&mut output, node, depth + 1);
            } else {
                self.append_inline(&mut pending, node, Style::default(), depth + 1);
            }
        }
        paragraph(&mut output, pending);
        output
    }

    fn append_block(&self, out: &mut Vec<Block>, node: &Node, depth: usize) {
        if depth > MAX_DEPTH {
            return;
        }
        let block = match node.name.as_str() {
            "p" => return paragraph(out, self.inlines(node, Style::default(), depth)),
            name @ ("h1" | "h2" | "h3" | "h4" | "h5" | "h6") => Block::Heading(
                i64::from(name.as_bytes()[1] - b'0'),
                trim_edges(self.inlines(node, Style::default(), depth)),
            ),
            "ul" | "ol" => {
                let kind = if node.name == "ol" {
                    ListKind::Ordered(node.attr("start").parse().unwrap_or(0))
                } else {
                    ListKind::Bullet
                };
                let items = self
                    .children(node)
                    .filter(|item| item.name == "li")
                    .map(|item| ListItem {
                        blocks: self.blocks(&item.children, depth),
                        done: false,
                    })
                    .collect();
                Block::List(kind, items)
            }
            "ac:task-list" => {
                let items = self
                    .children(node)
                    .filter(|node| node.name == "ac:task")
                    .map(|task| {
                        let mut item = ListItem {
                            blocks: Vec::new(),
                            done: false,
                        };
                        for part in self.children(task) {
                            match part.name.as_str() {
                                "ac:task-status" => {
                                    item.done = self.text(part).trim() == "complete"
                                }
                                "ac:task-body" => item.blocks = self.blocks(&part.children, depth),
                                _ => {}
                            }
                        }
                        item
                    })
                    .collect();
                Block::List(ListKind::Task, items)
            }
            "blockquote" => Block::Quote(self.blocks(&node.children, depth)),
            "pre" => Block::Code {
                language: String::new(),
                text: self.text(node).trim_matches('\n').into(),
            },
            "hr" => Block::Rule,
            "table" => Block::Table(self.table(node, depth)),
            "ac:structured-macro" | "ac:macro" => return self.append_macro(out, node, depth),
            "ac:adf-extension" => {
                if let Some(fallback) = self
                    .children(node)
                    .find(|child| child.name == "ac:adf-fallback")
                {
                    out.extend(self.blocks(&fallback.children, depth));
                }
                return;
            }
            _ => return out.extend(self.blocks(&node.children, depth)),
        };
        out.push(block);
    }

    fn table(&self, node: &Node, depth: usize) -> Vec<Vec<Vec<Inline>>> {
        let mut rows = Vec::new();
        for child in self.children(node) {
            match child.name.as_str() {
                "tr" => rows.push(child),
                "thead" | "tbody" | "tfoot" => {
                    rows.extend(self.children(child).filter(|row| row.name == "tr"))
                }
                _ => {}
            }
        }
        rows.into_iter()
            .map(|row| {
                self.children(row)
                    .filter(|cell| matches!(cell.name.as_str(), "td" | "th"))
                    .map(|cell| flatten_cell(self.blocks(&cell.children, depth)))
                    .collect()
            })
            .collect()
    }

    fn append_macro(&self, out: &mut Vec<Block>, node: &Node, depth: usize) {
        let name = node.attr("ac:name");
        let plain = self
            .children(node)
            .find(|child| child.name == "ac:plain-text-body");
        if matches!(name, "code" | "noformat") {
            let language = self
                .children(node)
                .find(|child| child.name == "ac:parameter" && child.attr("ac:name") == "language")
                .map(|parameter| fence_language(&self.text(parameter)))
                .unwrap_or_default();
            let text = plain
                .map(|body| self.text(body).trim_matches('\n').to_owned())
                .unwrap_or_default();
            out.push(Block::Code { language, text });
        } else if let Some(rich) = self
            .children(node)
            .find(|child| child.name == "ac:rich-text-body")
        {
            let blocks = self.blocks(&rich.children, depth);
            if matches!(name, "info" | "note" | "warning" | "tip" | "panel") {
                out.push(Block::Quote(blocks));
            } else {
                out.extend(blocks);
            }
        } else if let Some(plain) = plain {
            paragraph(
                out,
                vec![Inline::Text(
                    self.text(plain).trim().into(),
                    Style::default(),
                )],
            );
        }
    }

    fn inlines(&self, node: &Node, style: Style, depth: usize) -> Vec<Inline> {
        let mut result = Vec::new();
        for child in self.children(node) {
            self.append_inline(&mut result, child, style.clone(), depth + 1);
        }
        result
    }

    fn append_inline(&self, out: &mut Vec<Inline>, node: &Node, mut style: Style, depth: usize) {
        if depth > MAX_DEPTH {
            return;
        }
        if let Some(text) = &node.text {
            return append_text(out, collapse_whitespace(text), &style);
        }
        match node.name.as_str() {
            "br" => return out.push(Inline::Break),
            "strong" | "b" => style.strong = true,
            "em" | "i" => style.emphasis = true,
            "code" | "tt" => style.code = true,
            "s" | "del" | "strike" => style.strike = true,
            "span"
                if node
                    .attr("style")
                    .to_ascii_lowercase()
                    .contains("line-through") =>
            {
                style.strike = true
            }
            "a" => style.href = safe_href(node.attr("href")),
            "ac:link" => return self.append_link(out, node, style, depth),
            "ac:emoticon" => {
                return append_text(out, node.attr("ac:emoji-fallback").into(), &style);
            }
            "time" => return append_text(out, node.attr("datetime").into(), &style),
            "ac:structured-macro" => {
                if node.attr("ac:name") == "status"
                    && let Some(title) = self.children(node).find(|child| {
                        child.name == "ac:parameter" && child.attr("ac:name") == "title"
                    })
                {
                    append_text(out, self.text(title).trim().into(), &style);
                }
                return;
            }
            "ac:image" | "ac:placeholder" | "ac:parameter" | "ac:adf-attribute" | "ri:user"
            | "ri:attachment" | "ri:page" => return,
            "p" | "div" | "li" | "h1" | "h2" | "h3" | "h4" | "h5" | "h6" | "tr" | "blockquote"
            | "pre"
                if !out.is_empty() =>
            {
                out.push(Inline::Break)
            }
            _ => {}
        }
        for child in self.children(node) {
            self.append_inline(out, child, style.clone(), depth + 1);
        }
    }

    fn append_link(&self, out: &mut Vec<Inline>, node: &Node, mut style: Style, depth: usize) {
        let mut body = None;
        let mut fallback = String::new();
        for child in self.children(node) {
            match child.name.as_str() {
                "ac:link-body" => body = Some(child),
                "ac:plain-text-link-body" => fallback = self.text(child).trim().into(),
                "ri:page" if fallback.is_empty() => {
                    fallback = child.attr("ri:content-title").into()
                }
                "ri:attachment" if fallback.is_empty() => {
                    fallback = child.attr("ri:filename").into()
                }
                "ri:url" => {
                    let href = child.attr("ri:value");
                    style.href = safe_href(href);
                    if fallback.is_empty() {
                        fallback = href.into();
                    }
                }
                _ => {}
            }
        }
        if let Some(body) = body {
            for child in self.children(body) {
                self.append_inline(out, child, style.clone(), depth + 1);
            }
        } else {
            append_text(out, fallback, &style);
        }
    }

    fn children<'a>(&'a self, node: &'a Node) -> impl Iterator<Item = &'a Node> + 'a {
        node.children.iter().map(|&index| &self.nodes[index])
    }

    fn text(&self, node: &Node) -> String {
        let mut output = String::new();
        self.append_raw_text(&mut output, node, 0);
        output
    }

    fn append_raw_text(&self, out: &mut String, node: &Node, depth: usize) {
        if depth > MAX_DEPTH {
            return;
        }
        if let Some(text) = &node.text {
            out.push_str(text);
        }
        for child in self.children(node) {
            self.append_raw_text(out, child, depth + 1);
        }
    }
}

impl Node {
    fn attr(&self, name: &str) -> &str {
        self.attrs.get(name).map(String::as_str).unwrap_or("")
    }

    fn is_block(&self) -> bool {
        match self.name.as_str() {
            "p" | "h1" | "h2" | "h3" | "h4" | "h5" | "h6" | "ul" | "ol" | "ac:task-list"
            | "blockquote" | "pre" | "hr" | "table" | "div" | "section" | "ac:layout"
            | "ac:layout-section" | "ac:layout-cell" | "ac:rich-text-body" | "ac:adf-extension" => {
                true
            }
            "ac:structured-macro" | "ac:macro" => self.attr("ac:name") != "status",
            _ => false,
        }
    }
}

fn element_node(element: &BytesStart<'_>) -> Option<Node> {
    let name = std::str::from_utf8(element.name().as_ref())
        .ok()?
        .to_ascii_lowercase();
    let mut attrs = BTreeMap::new();
    for attribute in element.html_attributes().with_checks(false) {
        let attribute = attribute.ok()?;
        let key = std::str::from_utf8(attribute.key.as_ref())
            .ok()?
            .to_ascii_lowercase();
        let value = html_escape::decode_html_entities(std::str::from_utf8(&attribute.value).ok()?)
            .into_owned();
        attrs.insert(key, value);
    }
    Some(Node {
        name,
        attrs,
        ..Node::default()
    })
}

fn collapse_whitespace(text: &str) -> String {
    let mut output = String::new();
    let mut in_space = false;
    for character in text.chars() {
        if matches!(character, ' ' | '\t' | '\n' | '\r' | '\u{a0}') {
            if !in_space {
                output.push(' ');
            }
            in_space = true;
        } else {
            output.push(character);
            in_space = false;
        }
    }
    output
}
