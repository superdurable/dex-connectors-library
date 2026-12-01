// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

pub(crate) const MAX_DEPTH: usize = 64;

pub(crate) enum Block {
    Paragraph(Vec<Inline>),
    Heading(i64, Vec<Inline>),
    List(ListKind, Vec<ListItem>),
    Quote(Vec<Block>),
    Code { language: String, text: String },
    Rule,
    Table(Vec<Vec<Vec<Inline>>>),
}

pub(crate) enum ListKind {
    Bullet,
    Ordered(i64),
    Task,
}

pub(crate) struct ListItem {
    pub(crate) blocks: Vec<Block>,
    pub(crate) done: bool,
}

pub(crate) enum Inline {
    Text(String, Style),
    Break,
}

#[derive(Clone, Default, PartialEq)]
pub(crate) struct Style {
    pub(crate) strong: bool,
    pub(crate) emphasis: bool,
    pub(crate) code: bool,
    pub(crate) strike: bool,
    pub(crate) href: String,
}

pub(crate) fn render_document(blocks: &[Block], markdown: bool, limit: usize) -> (String, bool) {
    let rendered = render_blocks(blocks, markdown);
    let text = rendered.trim();
    if limit == 0 {
        return (text.to_owned(), false);
    }
    match text.char_indices().nth(limit) {
        Some((end, _)) => (text[..end].to_owned(), true),
        None => (text.to_owned(), false),
    }
}

fn render_blocks(blocks: &[Block], markdown: bool) -> String {
    blocks
        .iter()
        .map(|block| render_block(block, markdown))
        .filter(|text| !text.trim().is_empty())
        .collect::<Vec<_>>()
        .join("\n\n")
}

fn render_block(block: &Block, markdown: bool) -> String {
    match block {
        Block::Paragraph(inlines) => {
            let text = render_inlines(inlines, markdown);
            if !markdown {
                return text;
            }
            text.split('\n')
                .map(escape_line_start)
                .collect::<Vec<_>>()
                .join("\n")
        }
        Block::Heading(level, inlines) => {
            let text = render_inlines(inlines, markdown).replace('\n', " ");
            if markdown {
                format!("{} {text}", "#".repeat((*level).clamp(1, 6) as usize))
            } else {
                text
            }
        }
        Block::List(kind, items) => items
            .iter()
            .enumerate()
            .map(|(index, item)| {
                let marker = match kind {
                    ListKind::Bullet => "- ".into(),
                    ListKind::Ordered(start) => {
                        format!("{}. ", (*start).max(1).wrapping_add(index as i64))
                    }
                    ListKind::Task if item.done => "- [x] ".into(),
                    ListKind::Task => "- [ ] ".into(),
                };
                let indentation = " ".repeat(marker.len());
                let text = render_blocks(&item.blocks, markdown);
                let content = text
                    .split('\n')
                    .enumerate()
                    .map(|(index, line)| {
                        if index == 0 || line.is_empty() {
                            line.into()
                        } else {
                            format!("{indentation}{line}")
                        }
                    })
                    .collect::<Vec<String>>()
                    .join("\n");
                format!("{marker}{content}")
            })
            .collect::<Vec<_>>()
            .join("\n"),
        Block::Quote(blocks) => {
            let text = render_blocks(blocks, markdown);
            if !markdown {
                return text;
            }
            text.split('\n')
                .map(|line| {
                    if line.is_empty() {
                        ">".into()
                    } else {
                        format!("> {line}")
                    }
                })
                .collect::<Vec<String>>()
                .join("\n")
        }
        Block::Code { language, text } => {
            if !markdown {
                return text.clone();
            }
            let fence = fence(text, 3);
            format!("{fence}{language}\n{text}\n{fence}")
        }
        Block::Rule => "---".into(),
        Block::Table(rows) => render_table(rows, markdown),
    }
}

fn render_table(rows: &[Vec<Vec<Inline>>], markdown: bool) -> String {
    let mut lines = Vec::new();
    for (index, row) in rows.iter().enumerate() {
        let cells = row
            .iter()
            .map(|cell| {
                let text = render_inlines(cell, markdown).replace('\n', " ");
                if markdown {
                    text.replace('|', "\\|")
                } else {
                    text
                }
            })
            .collect::<Vec<_>>()
            .join(" | ");
        if markdown {
            lines.push(format!("| {cells} |"));
            if index == 0 {
                lines.push(format!("| {} |", vec!["---"; row.len()].join(" | ")));
            }
        } else {
            lines.push(cells);
        }
    }
    lines.join("\n")
}

fn render_inlines(inlines: &[Inline], markdown: bool) -> String {
    let mut output = String::new();
    for inline in inlines {
        match inline {
            Inline::Break => output.push('\n'),
            Inline::Text(text, _) if !markdown || text.trim().is_empty() => output.push_str(text),
            Inline::Text(text, style) => {
                let left = text.trim_start();
                let core = left.trim_end();
                output.push_str(&text[..text.len() - left.len()]);
                let mut formatted = if style.code {
                    let fence = fence(core, 1);
                    format!("{fence}{core}{fence}")
                } else {
                    escape_text(core)
                };
                for (enabled, delimiter) in [
                    (style.strike, "~~"),
                    (style.emphasis, "*"),
                    (style.strong, "**"),
                ] {
                    if enabled {
                        formatted = format!("{delimiter}{formatted}{delimiter}");
                    }
                }
                if !style.href.is_empty() {
                    let href = style
                        .href
                        .replace('(', "%28")
                        .replace(')', "%29")
                        .replace(' ', "%20");
                    formatted = format!("[{formatted}]({href})");
                }
                output.push_str(&formatted);
                output.push_str(&left[core.len()..]);
            }
        }
    }
    output
}

pub(crate) fn append_text(inlines: &mut Vec<Inline>, text: String, style: &Style) {
    if text.is_empty() {
        return;
    }
    if let Some(Inline::Text(previous, previous_style)) = inlines.last_mut()
        && previous_style == style
    {
        previous.push_str(&text);
        return;
    }
    inlines.push(Inline::Text(text, style.clone()));
}

pub(crate) fn trim_edges(mut inlines: Vec<Inline>) -> Vec<Inline> {
    let has_text =
        |inline: &Inline| matches!(inline, Inline::Text(text, _) if !text.trim().is_empty());
    let Some(first) = inlines.iter().position(has_text) else {
        return Vec::new();
    };
    let last = inlines
        .iter()
        .rposition(has_text)
        .expect("inline text exists");
    inlines.truncate(last + 1);
    inlines.drain(..first);
    if let Some(Inline::Text(text, _)) = inlines.first_mut() {
        *text = text.trim_start().into();
    }
    if let Some(Inline::Text(text, _)) = inlines.last_mut() {
        *text = text.trim_end().into();
    }
    inlines
}

pub(crate) fn paragraph(blocks: &mut Vec<Block>, inlines: Vec<Inline>) {
    let trimmed = trim_edges(inlines);
    if !trimmed.is_empty() {
        blocks.push(Block::Paragraph(trimmed));
    }
}

pub(crate) fn flatten_cell(blocks: Vec<Block>) -> Vec<Inline> {
    let mut inlines = Vec::new();
    for block in blocks {
        if !inlines.is_empty() {
            inlines.push(Inline::Break);
        }
        match block {
            Block::Paragraph(spans) | Block::Heading(_, spans) => inlines.extend(spans),
            block => append_text(&mut inlines, render_block(&block, false), &Style::default()),
        }
    }
    inlines
}

pub(crate) fn safe_href(input: &str) -> String {
    let href = input.trim();
    let lower = href.to_ascii_lowercase();
    if href.len() > 2048
        || href
            .bytes()
            .any(|byte| byte <= b' ' || matches!(byte, 0x7f | b'<' | b'>' | b'"'))
        || !["https://", "http://", "mailto:"]
            .iter()
            .any(|prefix| lower.starts_with(prefix))
    {
        return String::new();
    }
    href.into()
}

pub(crate) fn fence_language(input: &str) -> String {
    let name = input.trim().to_ascii_lowercase();
    if name.len() > 32
        || !name
            .bytes()
            .all(|byte| byte.is_ascii_alphanumeric() || b"+#-_.".contains(&byte))
    {
        String::new()
    } else {
        name
    }
}

fn fence(text: &str, minimum: usize) -> String {
    let mut largest = 0;
    let mut run = 0;
    for byte in text.bytes() {
        if byte == b'`' {
            run += 1;
            largest = largest.max(run);
        } else {
            run = 0;
        }
    }
    "`".repeat(minimum.max(largest + 1))
}

fn escape_text(text: &str) -> String {
    let mut result = String::new();
    let mut after_word = false;
    let mut characters = text.chars().peekable();
    while let Some(character) = characters.next() {
        if "\\`*[]~".contains(character)
            || (character == '_'
                && !(after_word && characters.peek().is_some_and(|next| next.is_alphanumeric())))
        {
            result.push('\\');
        }
        result.push(character);
        after_word = character.is_alphanumeric();
    }
    result
}

fn escape_line_start(line: &str) -> String {
    let text = line.trim_start_matches(' ');
    let offset = line.len() - text.len();
    if text.starts_with(['#', '>', '-', '+', '=', '|']) {
        return format!("{}\\{text}", &line[..offset]);
    }
    let digits = text
        .bytes()
        .take_while(|byte| byte.is_ascii_digit())
        .count();
    if digits > 0 && matches!(text.as_bytes().get(digits), Some(b'.' | b')')) {
        let index = offset + digits;
        return format!("{}\\{}", &line[..index], &line[index..]);
    }
    line.into()
}

#[cfg(test)]
#[path = "document_test.rs"]
mod tests;
