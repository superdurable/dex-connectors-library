// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::document::*;
use regex::Regex;
use std::{collections::HashMap, sync::LazyLock};

static BLOCK: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"(?-u)^(?:#{1,6}(?:\s|$)|[-+*](?:\s|$)|>|\x60{3}|~~~|(?:-\s*){3,}$|(?:\*\s*){3,}$|(?:_\s*){3,}$|=+\s*$)").expect("valid Markdown block pattern")
});
static ORDERED: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"(?-u)^(\d{1,9})[.)](?:\s|$)").expect("valid Markdown list pattern")
});

pub(super) enum RenderError {
    InvalidCell,
    TooDeep,
    TooLarge,
}

pub(super) fn render(
    tab: &DocumentTab,
    markdown: bool,
    limit: usize,
) -> Result<String, RenderError> {
    let mut counters = HashMap::new();
    let mut text = String::new();
    let mut previous = None;
    let mut trailing_newlines = 0usize;
    for element in &tab.body.content {
        let block = if let Some(paragraph) = &element.paragraph {
            render_paragraph(paragraph, markdown, &tab.lists, &mut counters)
        } else if let Some(table) = &element.table {
            render_table(table, markdown, limit)?.map(|text| (text, false))
        } else {
            None
        };
        if let Some((block, is_list)) = block {
            if let Some(was_list) = previous
                && !text.is_empty()
            {
                trailing_newlines += if markdown && !(was_list && is_list) {
                    2
                } else {
                    1
                };
            }
            let block = if text.is_empty() {
                block.trim_start_matches('\n')
            } else {
                &block
            };
            let content = block.trim_end_matches('\n');
            if !content.is_empty() {
                if text
                    .len()
                    .saturating_add(trailing_newlines)
                    .saturating_add(content.len())
                    > limit
                {
                    return Err(RenderError::TooLarge);
                }
                text.extend(std::iter::repeat_n('\n', trailing_newlines));
                text.push_str(content);
                trailing_newlines = 0;
            }
            trailing_newlines += block.len() - content.len();
            previous = Some(is_list);
        }
    }
    Ok(text)
}

fn render_paragraph(
    paragraph: &Paragraph,
    markdown: bool,
    lists: &HashMap<String, List>,
    counters: &mut HashMap<String, [usize; 9]>,
) -> Option<(String, bool)> {
    let (text, rule) = inline_text(paragraph, markdown);
    if let Some(bullet) = &paragraph.bullet {
        let level = bullet.nesting_level.clamp(0, 8) as usize;
        let ordered = lists
            .get(&bullet.list_id)
            .and_then(|list| list.list_properties.nesting_levels.get(level))
            .is_some_and(|style| {
                matches!(
                    style.glyph_type.as_str(),
                    "DECIMAL" | "ZERO_DECIMAL" | "UPPER_ALPHA" | "ALPHA" | "UPPER_ROMAN" | "ROMAN"
                )
            });
        let marker = if ordered {
            let counts = counters.entry(bullet.list_id.clone()).or_default();
            counts[level] += 1;
            counts[level + 1..].fill(0);
            format!("{}. ", counts[level])
        } else {
            "- ".to_owned()
        };
        let indent = if markdown { "    " } else { "  " };
        return Some((
            format!(
                "{}{marker}{}",
                indent.repeat(level),
                text.replace('\n', " ")
            ),
            true,
        ));
    }
    if text.trim().is_empty() {
        return if markdown {
            rule.then(|| ("---".into(), false))
        } else {
            Some((String::new(), false))
        };
    }
    let heading = match paragraph.paragraph_style.named_style_type.as_str() {
        "TITLE" | "HEADING_1" => 1,
        "SUBTITLE" | "HEADING_2" => 2,
        "HEADING_3" => 3,
        "HEADING_4" => 4,
        "HEADING_5" => 5,
        "HEADING_6" => 6,
        _ => 0,
    };
    if heading > 0 {
        let prefix = if markdown {
            format!("{} ", "#".repeat(heading))
        } else {
            String::new()
        };
        return Some((prefix + &text.replace('\n', " "), false));
    }
    if !markdown {
        return Some((text, false));
    }
    let escaped = text
        .split('\n')
        .map(|line| {
            if let Some(capture) = ORDERED.captures(line) {
                let pos = capture[1].len();
                format!("{}\\{}", &line[..pos], &line[pos..])
            } else if BLOCK.is_match(line) {
                format!("\\{line}")
            } else {
                line.to_owned()
            }
        })
        .collect::<Vec<_>>()
        .join("\n");
    Some((escaped, false))
}

fn inline_text(paragraph: &Paragraph, markdown: bool) -> (String, bool) {
    let mut text = String::new();
    let mut rule = false;
    for element in &paragraph.elements {
        if let Some(run) = &element.text_run {
            text.push_str(&run.content.replace('\u{e907}', "").replace('\u{b}', "\n"));
        } else if let Some(person) = &element.person {
            let props = &person.person_properties;
            text.push_str(if props.name.is_empty() {
                &props.email
            } else {
                &props.name
            });
        } else if let Some(link) = &element.rich_link {
            let props = &link.rich_link_properties;
            let title = if props.title.is_empty() {
                &props.uri
            } else {
                &props.title
            };
            if markdown && !props.uri.is_empty() {
                let label = title
                    .replace('\\', "\\\\")
                    .replace('[', "\\[")
                    .replace(']', "\\]");
                let uri = props
                    .uri
                    .replace(' ', "%20")
                    .replace('(', "%28")
                    .replace(')', "%29")
                    .replace('<', "%3C")
                    .replace('>', "%3E");
                text.push_str(&format!("[{label}]({uri})"));
            } else {
                text.push_str(title);
            }
        } else if let Some(date) = &element.date_element {
            text.push_str(&date.date_element_properties.display_text);
        } else if let Some(note) = &element.footnote_reference {
            text.push_str(if markdown { "[^" } else { "[" });
            text.push_str(&note.footnote_number);
            text.push(']');
        } else if element.horizontal_rule.is_some() {
            rule = true;
        }
    }
    if text.ends_with('\n') {
        text.pop();
    }
    (text, rule)
}

fn render_table(
    table: &Table,
    markdown: bool,
    limit: usize,
) -> Result<Option<String>, RenderError> {
    let width = table
        .table_rows
        .iter()
        .map(|row| row.table_cells.len())
        .max()
        .unwrap_or(0);
    if width == 0 {
        return Ok(None);
    }
    // Even empty cells need separators. Bound padding before expanding a ragged table.
    if width
        .saturating_sub(1)
        .saturating_mul(table.table_rows.len())
        > limit
    {
        return Err(RenderError::TooLarge);
    }
    let mut lines = Vec::new();
    for (index, row) in table.table_rows.iter().enumerate() {
        let mut cells = Vec::with_capacity(width);
        for cell in &row.table_cells {
            cells.push(cell_text(cell, markdown, 1)?);
        }
        cells.resize(width, String::new());
        if markdown {
            lines.push(format!("| {} |", cells.join(" | ")));
            if index == 0 {
                lines.push(format!("|{}", " --- |".repeat(width)));
            }
        } else {
            lines.push(cells.join("\t"));
        }
    }
    Ok(Some(lines.join("\n")))
}

fn cell_text(
    cell: &serde_json::value::RawValue,
    markdown: bool,
    depth: usize,
) -> Result<String, RenderError> {
    if depth > 16 {
        return Err(RenderError::TooDeep);
    }
    let cell: Content = serde_json::from_str::<Option<Content>>(cell.get())
        .map_err(|_| RenderError::InvalidCell)?
        .unwrap_or_default();
    let mut parts = Vec::new();
    for element in &cell.content {
        if let Some(paragraph) = &element.paragraph {
            let (text, _) = inline_text(paragraph, markdown);
            if !text.trim().is_empty() {
                parts.push(text);
            }
        } else if let Some(table) = &element.table {
            for cell in table.table_rows.iter().flat_map(|row| &row.table_cells) {
                let text = cell_text(cell, markdown, depth + 1)?;
                if !text.is_empty() {
                    parts.push(text);
                }
            }
        }
    }
    let text = parts.join(" ").replace('\n', " ");
    Ok(if markdown {
        text.replace('|', "\\|")
    } else {
        text.replace('\t', " ")
    })
}
