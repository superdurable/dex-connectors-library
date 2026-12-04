// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    document::Document,
    render::{RenderError, render},
};
use dex_connectors_sdk::FailureKind;
use serde::{Deserialize, Serialize};

/// Request first-tab text in Markdown or plain text.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetDocumentTextInput {
    /// Drive document ID selected in the connection picker or taken from the document URL.
    pub document_id: String,
    /// Requested rendering. An empty format selects Markdown.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub format: String,
}

/// First-tab rendering and the observed document revision.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetDocumentTextOutput {
    /// Document ID returned by Google.
    pub document_id: String,
    /// Document title shown in Drive.
    pub title: String,
    /// Revision for guarded writes, absent when the user has view-only access.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub revision_id: String,
    /// Resolved rendering format.
    pub format: String,
    /// Rendered text when the configured limit permits it.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub text: String,
    /// UTF-8 size of the returned text in bytes.
    pub byte_count: usize,
    /// Whether other top-level tabs or child tabs are present.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub has_other_tabs: bool,
}

pub(super) fn read_document(
    body: &[u8],
    format: &str,
    limit: usize,
) -> (
    &'static str,
    GetDocumentTextOutput,
    Option<(FailureKind, &'static str)>,
) {
    let Ok(document) = Document::decode(body) else {
        return (
            "invalidResponse",
            GetDocumentTextOutput::default(),
            Some((
                FailureKind::Protocol,
                "provider returned an invalid document",
            )),
        );
    };
    let first = &document.tabs[0];
    let mut output = GetDocumentTextOutput {
        document_id: document.document_id,
        title: document.title,
        revision_id: document.revision_id,
        format: format.into(),
        has_other_tabs: document.tabs.len() > 1 || !first.child_tabs.is_empty(),
        ..Default::default()
    };
    let tab = first.document_tab.as_ref().expect("validated first tab");
    match render(tab, format == "markdown", limit) {
        Ok(text) => {
            output.byte_count = text.len();
            output.text = text;
            ("read", output, None)
        }
        Err(RenderError::InvalidCell) => (
            "invalidResponse",
            GetDocumentTextOutput::default(),
            Some((
                FailureKind::Protocol,
                "provider returned an invalid document",
            )),
        ),
        Err(RenderError::TooLarge) => (
            "tooLarge",
            output,
            Some((
                FailureKind::ResponseTooLarge,
                "document text exceeds the configured limit",
            )),
        ),
        Err(RenderError::TooDeep) => (
            "invalidResponse",
            output,
            Some((
                FailureKind::Protocol,
                "document structure could not be rendered",
            )),
        ),
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    const POLICY: &[u8] = include_bytes!("../tests/fixtures/policy.json");
    #[test]
    fn matches_go_document_in_both_formats() {
        for (format, expected) in [
            ("markdown", include_str!("../tests/fixtures/policy.md")),
            ("plainText", include_str!("../tests/fixtures/policy.txt")),
        ] {
            let (branch, result, failure) = read_document(POLICY, format, expected.len());
            assert_eq!(branch, "read");
            assert!(failure.is_none());
            assert_eq!(result.text, expected);
            assert_eq!(result.byte_count, expected.len());
            assert!(result.has_other_tabs);
            let (branch, identity, _) = read_document(POLICY, format, expected.len() - 1);
            assert_eq!(branch, "tooLarge");
            assert!(identity.text.is_empty());
            assert_eq!(identity.document_id, result.document_id);
        }
    }
    #[test]
    fn rejects_malformed_document_and_supports_view_only_revisions() {
        let mut doc: serde_json::Value = serde_json::from_slice(POLICY).unwrap();
        doc.as_object_mut().unwrap().remove("revisionId");
        assert!(
            read_document(&serde_json::to_vec(&doc).unwrap(), "markdown", 10000)
                .1
                .revision_id
                .is_empty()
        );
        doc["tabs"][0]["documentTab"]["body"]["content"][1]["paragraph"]["elements"][0]["textRun"]
            ["content"] = serde_json::json!(false);
        assert_eq!(
            read_document(&serde_json::to_vec(&doc).unwrap(), "markdown", 10000).0,
            "invalidResponse"
        );
    }
}

#[cfg(test)]
mod table_tests {
    use super::*;
    use serde_json::{Value, json};

    fn resource(content: Value) -> Vec<u8> {
        serde_json::to_vec(&json!({"documentId":"doc","tabs":[{"tabProperties":{"tabId":"t.0"},"documentTab":{"body":{"content":content}}}]})).unwrap()
    }

    #[test]
    fn limits_nested_tables_and_keeps_document_identity() {
        let mut content = json!([{"paragraph":{"elements":[{"textRun":{"content":"x\n"}}]}}]);
        for depth in 1..=17 {
            let table = json!({"table":{"tableRows":[{"tableCells":[{"content":content}]}]}});
            let body = resource(json!([table,{"endIndex":3,"paragraph":{}}]));
            let (branch, value, _) = read_document(&body, "plainText", 16);
            if depth <= 16 {
                assert_eq!(branch, "read");
                assert_eq!(value.text, "x");
            } else {
                assert_eq!(branch, "invalidResponse");
                assert_eq!(value.document_id, "doc");
            }
            content = json!([table]);
        }
    }

    #[test]
    fn bounds_padding_before_expanding_ragged_tables() {
        let rows: Vec<_> = (0..64)
            .map(|index| json!({"tableCells":vec![json!({});if index==0{64}else{1}]}))
            .collect();
        let body = resource(json!([{"table":{"tableRows":rows}},{"endIndex":4,"paragraph":{}}]));
        let (branch, result, _) = read_document(&body, "plainText", 100);
        assert_eq!(branch, "tooLarge");
        assert!(result.text.is_empty());
    }
}
