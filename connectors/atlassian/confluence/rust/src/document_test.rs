// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::render_document;
use crate::{adf::parse_adf, storage::parse_storage};

#[test]
fn converts_confluence_storage_macros_and_nested_blocks() {
    let storage = concat!(
        r#"<h2>Scope&nbsp;and   intent</h2>"#,
        r#"<p>Applies to <strong>all</strong> staff.<br/>See <a href="https://example.com/x">policy</a> and "#,
        r#"<ac:link><ri:page ri:content-title="Leave policy" /><ac:plain-text-link-body><![CDATA[leave]]></ac:plain-text-link-body></ac:link>.</p>"#,
        r#"<ac:structured-macro ac:name="info" ac:schema-version="1"><ac:rich-text-body><p>Reviewed yearly.</p></ac:rich-text-body></ac:structured-macro>"#,
        r#"<ac:structured-macro ac:name="code"><ac:parameter ac:name="language">go</ac:parameter><ac:plain-text-body><![CDATA[if a < b {"#,
        "\n",
        r#"}]]></ac:plain-text-body></ac:structured-macro>"#,
        r#"<ul><li><p>First</p><ol><li>nested</li></ol></li><li>Second <ac:structured-macro ac:name="status"><ac:parameter ac:name="title">DONE</ac:parameter></ac:structured-macro></li></ul>"#,
        r#"<ac:task-list><ac:task><ac:task-id>1</ac:task-id><ac:task-status>complete</ac:task-status><ac:task-body>Sign</ac:task-body></ac:task></ac:task-list>"#,
        r#"<table><tbody><tr><th>Role</th><th>Days</th></tr><tr><td><p>Staff | team</p></td><td>2</td></tr></tbody></table>"#,
        r#"<ac:structured-macro ac:name="toc"/><p><ac:image><ri:attachment ri:filename="x.png"/></ac:image>1. not a list</p>"#,
    );
    let blocks = parse_storage(storage).unwrap();
    let (markdown, truncated) = render_document(&blocks, true, 0);
    assert!(!truncated);
    assert_eq!(
        markdown,
        [
            "## Scope and intent",
            "",
            "Applies to **all** staff.",
            "See [policy](https://example.com/x) and leave.",
            "",
            "> Reviewed yearly.",
            "",
            "```go",
            "if a < b {",
            "}",
            "```",
            "",
            "- First",
            "",
            "  1. nested",
            "- Second DONE",
            "",
            "- [x] Sign",
            "",
            "| Role | Days |",
            "| --- | --- |",
            r"| Staff \| team | 2 |",
            "",
            r"1\. not a list",
        ]
        .join("\n")
    );
}

#[test]
fn converts_atlas_doc_format_marks_and_blocks() {
    let document = r#"{"type":"doc","version":1,"content":[
        {"type":"heading","attrs":{"level":3},"content":[{"type":"text","text":"Impact"}]},
        {"type":"paragraph","content":[
            {"type":"text","text":"Bold","marks":[{"type":"strong"}]},{"type":"text","text":" and "},
            {"type":"text","text":"site","marks":[{"type":"link","attrs":{"href":"https://example.com"}}]},
            {"type":"hardBreak"},{"type":"mention","attrs":{"text":"@Ada"}},{"type":"text","text":" "},
            {"type":"date","attrs":{"timestamp":"1790726400000"}}]},
        {"type":"orderedList","attrs":{"order":2},"content":[
            {"type":"listItem","content":[{"type":"paragraph","content":[{"type":"text","text":"two"}]}]}]},
        {"type":"taskList","content":[{"type":"taskItem","attrs":{"state":"DONE"},"content":[{"type":"text","text":"done"}]}]},
        {"type":"panel","attrs":{"panelType":"info"},"content":[{"type":"paragraph","content":[{"type":"text","text":"Note"}]}]},
        {"type":"codeBlock","attrs":{"language":"sql"},"content":[{"type":"text","text":"select 1"}]},
        {"type":"table","content":[
            {"type":"tableRow","content":[{"type":"tableHeader","content":[{"type":"paragraph","content":[{"type":"text","text":"A"}]}]}]},
            {"type":"tableRow","content":[{"type":"tableCell","content":[{"type":"paragraph","content":[{"type":"text","text":"1"}]}]}]}]},
        {"type":"mediaSingle","content":[{"type":"media","attrs":{"id":"x"}}]},
        {"type":"rule"}]}"#;
    let blocks = parse_adf(document).unwrap();
    let (markdown, truncated) = render_document(&blocks, true, 0);
    assert!(!truncated);
    assert_eq!(
        markdown,
        [
            "### Impact",
            "",
            "**Bold** and [site](https://example.com)",
            "@Ada 2026-09-30",
            "",
            "2. two",
            "",
            "- [x] done",
            "",
            "> Note",
            "",
            "```sql",
            "select 1",
            "```",
            "",
            "| A |",
            "| --- |",
            "| 1 |",
            "",
            "---",
        ]
        .join("\n")
    );
    assert!(parse_adf(r#"{"type":"paragraph"}"#).is_none());
}

#[test]
fn bounds_nesting_and_truncates_text_by_unicode_characters() {
    let markup = "<p>héllo <strong>wörld</strong><br />see <a href=\"javascript:alert(1)\">elsewhere</a></p>";
    let blocks = parse_storage(markup).unwrap();
    assert_eq!(render_document(&blocks, false, 4), ("héll".into(), true));
    assert_eq!(
        render_document(&blocks, true, 0),
        ("héllo **wörld**\nsee elsewhere".into(), false)
    );
    let deep = format!("{}nested{}", "<div>".repeat(5000), "</div>".repeat(5000));
    assert_eq!(
        render_document(&parse_storage(&deep).unwrap(), true, 10),
        ("".into(), false)
    );
    assert!(parse_storage("<p>unterminated <![CDATA[ x").is_none());
    assert_eq!(
        render_document(&parse_storage("<p>open <strong>bold").unwrap(), true, 0),
        ("open **bold**".into(), false)
    );
}
