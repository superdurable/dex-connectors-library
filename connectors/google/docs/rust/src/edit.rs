// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::document::{Content, Document, valid_id};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::sync::LazyLock;

/// Append plain paragraphs at a revision returned by Google Docs.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AppendTextInput {
    /// Google Drive document ID.
    pub document_id: String,
    /// Revision that must still be current for the batch to apply.
    pub required_revision_id: String,
    /// Nonblank text, with paragraphs separated by newlines.
    pub text: String,
}

/// Replace the first tab's whole body or named placeholders at a specific revision.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReplaceDocumentTextInput {
    /// Google Drive document ID.
    pub document_id: String,
    /// Revision that must still be current for the batch to apply.
    pub required_revision_id: String,
    /// Either wholeBody or placeholders.
    pub target: String,
    /// New whole-body text. An empty value clears the body.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub text: String,
    /// Case-sensitive substitutions when target is placeholders.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub placeholders: Vec<PlaceholderReplacement>,
}

/// One literal substring and its replacement.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct PlaceholderReplacement {
    /// Nonblank substring to find in the first tab.
    pub placeholder: String,
    /// Replacement text. An empty string removes the placeholder.
    pub text: String,
}

/// Document revision and read-back evidence after an append or replacement.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DocumentEditOutput {
    /// Selected Google Drive document ID.
    pub document_id: String,
    /// Revision returned by Google, if available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub revision_id: String,
    /// True when read-back confirms the desired state without writing.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub was_already_applied: bool,
    /// Requested placeholders missing from the first tab, in input order.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub missing_placeholders: Vec<String>,
    /// Occurrence counts reported for a completed placeholder batch.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub replacements: Vec<PlaceholderReplacementResult>,
}

/// Google Docs' occurrence count for a single substitution.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PlaceholderReplacementResult {
    /// Substring requested by the application.
    pub placeholder: String,
    /// Number of matching occurrences changed in the batch.
    pub occurrences_changed: i64,
}

pub(super) enum Edit<'a> {
    Append(&'a AppendTextInput),
    Replace(&'a ReplaceDocumentTextInput),
}
impl Edit<'_> {
    pub(super) fn document_id(&self) -> &str {
        match self {
            Self::Append(i) => &i.document_id,
            Self::Replace(i) => &i.document_id,
        }
    }
    pub(super) fn revision(&self) -> &str {
        match self {
            Self::Append(i) => &i.required_revision_id,
            Self::Replace(i) => &i.required_revision_id,
        }
    }
    pub(super) fn operation(&self) -> &'static str {
        match self {
            Self::Append(_) => "appendText",
            Self::Replace(_) => "replaceDocumentText",
        }
    }
    pub(super) fn applied(&self) -> &'static str {
        match self {
            Self::Append(_) => "appended",
            Self::Replace(_) => "replaced",
        }
    }
    pub(super) fn validate(&self, limit: usize) -> bool {
        static REVISION: LazyLock<regex::Regex> = LazyLock::new(|| {
            regex::Regex::new(r"^[\pL\pM\pN\pP\pS]+$").expect("valid revision pattern")
        });
        if !valid_id(self.document_id(), false)
            || self.revision().len() > 1024
            || !REVISION.is_match(self.revision())
        {
            return false;
        }
        match self {
            Self::Append(i) => !i.text.trim().is_empty() && valid_text(&i.text, limit),
            Self::Replace(i) if i.target == "wholeBody" => {
                i.placeholders.is_empty() && valid_text(&i.text, limit)
            }
            Self::Replace(i) => {
                if i.target != "placeholders"
                    || !i.text.is_empty()
                    || !(1..=50).contains(&i.placeholders.len())
                {
                    return false;
                }
                let mut remaining = limit;
                for (index, item) in i.placeholders.iter().enumerate() {
                    if item.placeholder.trim().is_empty()
                        || item.placeholder.contains(['\n', '\u{b}'])
                        || !valid_text(&item.placeholder, 256)
                        || !valid_text(&item.text, remaining)
                    {
                        return false;
                    }
                    remaining -= item.text.len();
                    if i.placeholders
                        .iter()
                        .enumerate()
                        .any(|(other_index, other)| {
                            index != other_index && other.placeholder.contains(&item.placeholder)
                                || item.text.contains(&other.placeholder)
                        })
                    {
                        return false;
                    }
                }
                true
            }
        }
    }
    pub(super) fn held(&self, body: &str) -> bool {
        match self {
            Self::Append(i) => body
                .strip_suffix('\n')
                .and_then(|value| value.strip_suffix(&i.text))
                .is_some_and(|prefix| prefix.is_empty() || prefix.ends_with('\n')),
            Self::Replace(i) if i.target == "wholeBody" => body.strip_suffix('\n') == Some(&i.text),
            Self::Replace(i) => i
                .placeholders
                .iter()
                .all(|p| !body.contains(&p.placeholder) && body.contains(&p.text)),
        }
    }
    pub(super) fn missing(&self, body: &str) -> Vec<String> {
        match self {
            Self::Replace(i) => i
                .placeholders
                .iter()
                .filter(|p| !body.contains(&p.placeholder))
                .map(|p| p.placeholder.clone())
                .collect(),
            _ => Vec::new(),
        }
    }
    pub(super) fn output(&self, revision: &str, already: bool) -> DocumentEditOutput {
        DocumentEditOutput {
            document_id: self.document_id().into(),
            revision_id: revision.into(),
            was_already_applied: already,
            ..Default::default()
        }
    }
    pub(super) fn batch(&self, doc: &Document, body: &str) -> Result<Value, &'static str> {
        if doc.revision_id != self.revision() || self.revision().is_empty() {
            return Err("document revision changed");
        }
        let first = &doc.tabs[0];
        let tab = &first.tab_properties.tab_id;
        let content = &first
            .document_tab
            .as_ref()
            .expect("validated tab")
            .body
            .content;
        let end = content.last().expect("validated final paragraph").end_index - 1;
        let mut requests = Vec::new();
        match self {
            Self::Append(i) => insert_paragraphs(
                &mut requests,
                tab,
                end,
                if body == "\n" { "" } else { "\n" },
                &i.text,
            )?,
            Self::Replace(i) if i.target == "wholeBody" => {
                let first = &content[0];
                let start = if first.section_break.is_some() {
                    first.end_index
                } else {
                    first.start_index
                };
                if end > start {
                    requests.push(json!({"deleteContentRange":{"range":{"startIndex":start,"endIndex":end,"tabId":tab}}}));
                }
                if !i.text.is_empty() {
                    insert_paragraphs(&mut requests, tab, start, "", &i.text)?;
                }
            }
            Self::Replace(i) => {
                for p in &i.placeholders {
                    if !body.contains(&p.placeholder) {
                        return Err("missing placeholder");
                    }
                    requests.push(json!({"replaceAllText":{"containsText":{"text":p.placeholder,"matchCase":true},"replaceText":p.text,"tabsCriteria":{"tabIds":[tab]}}}));
                }
            }
        }
        Ok(json!({"requests":requests,"writeControl":{"requiredRevisionId":self.revision()}}))
    }
}

pub(super) fn valid_text(text: &str, limit: usize) -> bool {
    text.len() <= limit
        && !text
            .chars()
            .any(|c| matches!(c,'\0'..='\u{8}'|'\u{c}'..='\u{1f}'|'\u{e000}'..='\u{f8ff}'))
}

fn insert_paragraphs(
    requests: &mut Vec<Value>,
    tab: &str,
    index: i64,
    separator: &str,
    text: &str,
) -> Result<(), &'static str> {
    let start = index
        .checked_add(separator.len() as i64)
        .ok_or("invalid document range")?;
    let end = start
        .checked_add(text.encode_utf16().count() as i64)
        .ok_or("invalid document range")?;
    let range = json!({"startIndex":start,"endIndex":end,"tabId":tab});
    requests.extend([
        json!({"insertText":{"location":{"index":index,"tabId":tab},"text":format!("{separator}{text}")}}),
        json!({"deleteParagraphBullets":{"range":range}}),
        json!({"updateParagraphStyle":{"range":range,"fields":"*","paragraphStyle":{"namedStyleType":"NORMAL_TEXT"}}}),
        json!({"updateTextStyle":{"range":range,"fields":"*","textStyle":{}}})
    ]);
    Ok(())
}

pub(super) fn body_text(document: &Document) -> Result<String, &'static str> {
    let mut text = String::new();
    append_body(
        &document.tabs[0]
            .document_tab
            .as_ref()
            .expect("validated tab")
            .body,
        0,
        &mut text,
    )?;
    Ok(text)
}
fn append_body(content: &Content, depth: usize, text: &mut String) -> Result<(), &'static str> {
    if depth > 16 {
        return Err("document tables are nested too deeply");
    }
    for element in &content.content {
        if let Some(paragraph) = &element.paragraph {
            for part in &paragraph.elements {
                if let Some(run) = &part.text_run {
                    text.push_str(&run.content);
                } else {
                    text.push('\u{e907}');
                }
            }
        } else if let Some(table) = &element.table {
            for cell in table.table_rows.iter().flat_map(|r| &r.table_cells) {
                let child = serde_json::from_str::<Option<Content>>(cell.get())
                    .map_err(|_| "invalid table cell")?
                    .unwrap_or_default();
                append_body(&child, depth + 1, text)?;
            }
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn document(content: Value) -> Document {
        Document::decode(&serde_json::to_vec(&json!({"documentId":"doc","revisionId":"rev","tabs":[{"tabProperties":{"tabId":"t.0"},"documentTab":{"body":{"content":content}}}]})).unwrap()).unwrap()
    }

    #[test]
    fn append_uses_utf16_indices_and_recovers_only_a_complete_paragraph() {
        let input = AppendTextInput {
            document_id: "doc".into(),
            required_revision_id: "rev".into(),
            text: "😀".into(),
        };
        let edit = Edit::Append(&input);
        assert!(!edit.validate(3));
        assert!(edit.validate(4));
        let doc = document(
            json!([{"endIndex":2,"paragraph":{"elements":[{"textRun":{"content":"\n"}}]}}]),
        );
        let batch = edit.batch(&doc, &body_text(&doc).unwrap()).unwrap();
        assert_eq!(batch["requests"][0]["insertText"]["text"], "😀");
        assert_eq!(
            batch["requests"][1]["deleteParagraphBullets"]["range"]["endIndex"],
            3
        );
        assert!(edit.held("previous\n😀\n"));
        assert!(!edit.held("previous😀\n"));
    }

    #[test]
    fn placeholders_span_runs_but_not_embedded_objects() {
        let doc = document(
            json!([{"endIndex":42,"paragraph":{"elements":[{"textRun":{"content":"{{own"}},{"textRun":{"content":"er}} "}},{"textRun":{"content":"{{tea"}},{"person":{}},{"textRun":{"content":"m}}\n"}}]}}]),
        );
        let input = ReplaceDocumentTextInput {
            document_id: "doc".into(),
            required_revision_id: "rev".into(),
            target: "placeholders".into(),
            text: "".into(),
            placeholders: vec![
                PlaceholderReplacement {
                    placeholder: "{{owner}}".into(),
                    text: "Ana".into(),
                },
                PlaceholderReplacement {
                    placeholder: "{{team}}".into(),
                    text: "".into(),
                },
            ],
        };
        let edit = Edit::Replace(&input);
        let text = body_text(&doc).unwrap();
        assert_eq!(edit.missing(&text), ["{{team}}"]);
        assert!(edit.batch(&doc, &text).is_err());
        assert!(!edit.held("Ana {{team}}\n"));
        assert!(edit.held("Ana\n"));
        let mut ambiguous = input.clone();
        ambiguous.placeholders[1].placeholder = "owner".into();
        assert!(!Edit::Replace(&ambiguous).validate(100));
        ambiguous.placeholders[1].placeholder = "Ana".into();
        assert!(!Edit::Replace(&ambiguous).validate(100));
    }
}
