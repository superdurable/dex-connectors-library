// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    document::{MAX_DEPTH, render_document, safe_href},
    storage::parse_storage,
};
use pulldown_cmark::{Event, Options, Parser, Tag};

pub(crate) fn convert(body: &str, format: &str) -> Result<String, &'static str> {
    if body.trim().is_empty() {
        return Err("body is required");
    }
    if body.chars().count() > 262_144 {
        return Err("body cannot exceed 262144 characters");
    }
    if body
        .bytes()
        .any(|byte| byte == 127 || (byte < b' ' && !matches!(byte, b'\n' | b'\r' | b'\t')))
    {
        return Err("body cannot contain control characters");
    }
    let body = body.replace("\r\n", "\n").replace('\r', "\n");
    match format {
        "" | "markdown" => Ok(markdown_storage(&body)),
        "plainText" => Ok(plain_storage(&body)),
        _ => Err("bodyFormat must be markdown or plainText"),
    }
}

pub(crate) fn comparison(storage: &str) -> Option<String> {
    let blocks = parse_storage(storage)?;
    Some(
        render_document(&blocks, false, 0)
            .0
            .chars()
            .filter(|character| !character.is_whitespace())
            .collect(),
    )
}

fn plain_storage(body: &str) -> String {
    let mut storage = String::new();
    let mut paragraph = Vec::new();
    for line in body.split('\n').chain(std::iter::once("")) {
        if line.trim().is_empty() {
            if !paragraph.is_empty() {
                storage.push_str("<p>");
                let last = paragraph.len() - 1;
                for (index, text) in paragraph.drain(..).enumerate() {
                    let text: &str = text;
                    if index != 0 {
                        storage.push_str("<br />");
                    }
                    let text = if index == 0 { text.trim_start() } else { text };
                    let text = if index == last { text.trim_end() } else { text };
                    escape(&mut storage, text, false);
                }
                storage.push_str("</p>");
            }
        } else {
            paragraph.push(line);
        }
    }
    storage
}

enum Markdown<'source> {
    Block(Tag<'source>, Vec<Markdown<'source>>, &'source str),
    Leaf(Event<'source>),
}

fn markdown_storage(body: &str) -> String {
    let options =
        Options::ENABLE_TABLES | Options::ENABLE_STRIKETHROUGH | Options::ENABLE_TASKLISTS;
    let mut parser = Parser::new_ext(body, options).into_offset_iter();
    let blocks = read_blocks(body, &mut parser, 0);
    let mut storage = String::new();
    render(&mut storage, &blocks);
    storage
}

fn read_blocks<'source>(
    body: &'source str,
    parser: &mut impl Iterator<Item = (Event<'source>, std::ops::Range<usize>)>,
    depth: usize,
) -> Vec<Markdown<'source>> {
    let mut blocks = Vec::new();
    while let Some((event, range)) = parser.next() {
        match event {
            Event::End(_) => break,
            Event::Start(tag) if depth < MAX_DEPTH => blocks.push(Markdown::Block(
                tag,
                read_blocks(body, parser, depth + 1),
                &body[range],
            )),
            Event::Start(_) => {
                let mut remaining = 1usize;
                for (event, _) in parser.by_ref() {
                    match event {
                        Event::Start(_) => remaining += 1,
                        Event::End(_) => remaining -= 1,
                        _ => {}
                    }
                    if remaining == 0 {
                        break;
                    }
                }
                blocks.push(Markdown::Leaf(Event::Text(body[range].into())));
            }
            event => blocks.push(Markdown::Leaf(event)),
        }
    }
    blocks
}

fn render(storage: &mut String, nodes: &[Markdown<'_>]) {
    for node in nodes {
        match node {
            Markdown::Block(tag, children, source) => render_block(storage, tag, children, source),
            Markdown::Leaf(event) => match event {
                Event::Text(text) | Event::Html(text) | Event::InlineHtml(text) => {
                    escape(storage, text, false);
                }
                Event::Code(text) => {
                    storage.push_str("<code>");
                    escape(storage, text, false);
                    storage.push_str("</code>");
                }
                Event::HardBreak | Event::SoftBreak => storage.push_str("<br />"),
                Event::Rule => storage.push_str("<hr />"),
                _ => {}
            },
        }
    }
}

fn render_block(storage: &mut String, tag: &Tag<'_>, children: &[Markdown<'_>], source: &str) {
    let (opening, closing) = match tag {
        Tag::Paragraph => ("<p>", "</p>"),
        Tag::BlockQuote(_) => ("<blockquote>", "</blockquote>"),
        Tag::CodeBlock(pulldown_cmark::CodeBlockKind::Fenced(_)) => {
            storage.push_str("<pre>");
            let text: String = children
                .iter()
                .filter_map(|child| match child {
                    Markdown::Leaf(Event::Text(text)) => Some(text.as_ref()),
                    _ => None,
                })
                .collect();
            escape(storage, text.strip_suffix('\n').unwrap_or(&text), false);
            storage.push_str("</pre>");
            return;
        }
        Tag::Strong => ("<strong>", "</strong>"),
        Tag::Emphasis => ("<em>", "</em>"),
        Tag::Strikethrough => ("<span style=\"text-decoration: line-through;\">", "</span>"),
        Tag::Table(_) => ("<table><tbody>", "</tbody></table>"),
        Tag::TableHead => {
            storage.push_str("<tr>");
            for cell in children {
                if let Markdown::Block(Tag::TableCell, content, _) = cell {
                    storage.push_str("<th>");
                    render(storage, content);
                    storage.push_str("</th>");
                }
            }
            storage.push_str("</tr>");
            return;
        }
        Tag::TableRow => ("<tr>", "</tr>"),
        Tag::TableCell => ("<td>", "</td>"),
        Tag::Heading { level, .. } if source.trim_start().starts_with('#') => {
            storage.push_str(&format!("<{level}>"));
            render(storage, children);
            storage.push_str(&format!("</{level}>"));
            return;
        }
        Tag::Link {
            link_type: pulldown_cmark::LinkType::Inline | pulldown_cmark::LinkType::Autolink,
            dest_url,
            ..
        } => {
            let href = safe_href(dest_url);
            if href.is_empty() {
                render(storage, children);
                return;
            }
            storage.push_str("<a href=\"");
            escape(storage, &href, true);
            storage.push_str("\">");
            render(storage, children);
            storage.push_str("</a>");
            return;
        }
        Tag::List(start) => {
            render_list(storage, *start, children);
            return;
        }
        Tag::Item => {
            render_item(storage, children);
            return;
        }
        Tag::Image { .. } | Tag::Link { .. } => {
            escape(storage, source, false);
            return;
        }
        Tag::HtmlBlock | Tag::Heading { .. } | Tag::CodeBlock(_) => {
            storage.push_str("<p>");
            escape(storage, source.trim_end_matches('\n'), false);
            storage.push_str("</p>");
            return;
        }
        _ => {
            render(storage, children);
            return;
        }
    };
    storage.push_str(opening);
    render(storage, children);
    storage.push_str(closing);
}

fn render_list(storage: &mut String, start: Option<u64>, items: &[Markdown<'_>]) {
    if start.is_none() && items.iter().all(|item| task_status(item).is_some()) {
        storage.push_str("<ac:task-list>");
        for item in items {
            if let Markdown::Block(Tag::Item, children, _) = item {
                storage.push_str("<ac:task><ac:task-status>");
                storage.push_str(if task_status(item) == Some(true) {
                    "complete"
                } else {
                    "incomplete"
                });
                storage.push_str("</ac:task-status><ac:task-body>");
                render_item(storage, children);
                storage.push_str("</ac:task-body></ac:task>");
            }
        }
        storage.push_str("</ac:task-list>");
        return;
    }
    let tag = if start.is_some() { "ol" } else { "ul" };
    storage.push_str(&format!("<{tag}"));
    if let Some(start) = start.filter(|start| *start > 1) {
        storage.push_str(&format!(" start=\"{start}\""));
    }
    storage.push('>');
    for item in items {
        storage.push_str("<li>");
        if let Some(done) = task_status(item) {
            storage.push_str(if done { "[x] " } else { "[ ] " });
        }
        render(storage, std::slice::from_ref(item));
        storage.push_str("</li>");
    }
    storage.push_str(&format!("</{tag}>"));
}

fn task_status(node: &Markdown<'_>) -> Option<bool> {
    match node {
        Markdown::Block(Tag::Item | Tag::Paragraph, children, _) => {
            children.first().and_then(task_status)
        }
        Markdown::Leaf(Event::TaskListMarker(done)) => Some(*done),
        _ => None,
    }
}

fn render_item(storage: &mut String, children: &[Markdown<'_>]) {
    if let Some((Markdown::Block(Tag::Paragraph, paragraph, _), rest)) = children.split_first() {
        render(storage, paragraph);
        render(storage, rest);
    } else {
        render(storage, children);
    }
}

fn escape(storage: &mut String, text: &str, attribute: bool) {
    for character in text.chars() {
        match character {
            '&' => storage.push_str("&amp;"),
            '<' => storage.push_str("&lt;"),
            '>' => storage.push_str("&gt;"),
            '"' if attribute => storage.push_str("&quot;"),
            '\'' if attribute => storage.push_str("&#39;"),
            _ => storage.push(character),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::convert;

    #[test]
    fn matches_go_storage_for_confluence_markdown() {
        let markdown = concat!(
            "# Remote work\n\n",
            "**See** [the handbook](https://example.com/handbook?a=1&b=2).\n",
            "Use `vpn connect` and ~~fax~~ email.\n\n",
            "- Ask your manager\n  - in writing\n- Log the days\n\n",
            "3. third\n4. fourth\n\n",
            "- [x] signed\n- [ ] filed\n\n",
            "> Approved by HR\n\n",
            "```bash\necho '<b>' && exit\n\n```\n\n",
            "| Role | Days |\n| --- | ---: |\n| Staff | 2 |\n\n",
            "---\n\n",
            "Plain <script>alert(1)</script> & snake_case_name, [bad](javascript:alert(1)).",
        );
        let expected = concat!(
            "<h1>Remote work</h1>",
            "<p><strong>See</strong> <a href=\"https://example.com/handbook?a=1&amp;b=2\">the handbook</a>.<br />",
            "Use <code>vpn connect</code> and <span style=\"text-decoration: line-through;\">fax</span> email.</p>",
            "<ul><li>Ask your manager<ul><li>in writing</li></ul></li><li>Log the days</li></ul>",
            "<ol start=\"3\"><li>third</li><li>fourth</li></ol>",
            "<ac:task-list><ac:task><ac:task-status>complete</ac:task-status><ac:task-body>signed</ac:task-body></ac:task>",
            "<ac:task><ac:task-status>incomplete</ac:task-status><ac:task-body>filed</ac:task-body></ac:task></ac:task-list>",
            "<blockquote><p>Approved by HR</p></blockquote>",
            "<pre>echo '&lt;b&gt;' &amp;&amp; exit\n</pre>",
            "<table><tbody><tr><th>Role</th><th>Days</th></tr><tr><td>Staff</td><td>2</td></tr></tbody></table>",
            "<hr />",
            "<p>Plain &lt;script&gt;alert(1)&lt;/script&gt; &amp; snake_case_name, bad.</p>",
        );
        assert_eq!(convert(markdown, "").unwrap(), expected);
    }

    #[test]
    fn escapes_plain_text_and_preserves_single_breaks() {
        let plain = "\r\n# Not a heading\r\n**not bold** <b>\n  \n\n\nNew paragraph\n";
        assert_eq!(
            convert(plain, "plainText").unwrap(),
            "<p># Not a heading<br />**not bold** &lt;b&gt;</p><p>New paragraph</p>"
        );
        assert!(convert("  ", "markdown").is_err());
        assert!(convert("bell\u{7}", "markdown").is_err());
        assert!(convert(&"é".repeat(262_145), "plainText").is_err());
        assert!(convert("plain", "html").is_err());
    }
}
