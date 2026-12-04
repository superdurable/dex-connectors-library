// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use crate::edit::{Edit, body_text};
use sdk::{
    CallId, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition, MutationStep,
    MutationStepConfig,
};

type Attempt = MutationAttempt<DocumentEditOutput>;

fn run_edit(connection: &Connection, call: &Call<'_>, edit: Edit<'_>) -> Attempt {
    let operation = edit.operation();
    let problem = |kind, message| Failure::new(kind, "google-docs", operation, message);
    let failed = |branch, kind, message, receipt| {
        MutationAttempt::branch(
            branch,
            DocumentEditOutput::default(),
            receipt,
            Some(problem(kind, message)),
        )
    };
    if !edit.validate(connection.max_text_bytes) {
        return failed(
            "defect",
            FailureKind::Validation,
            "invalid document edit input",
            Receipt::default(),
        );
    }
    let mut session = match connection.session(call) {
        Ok(value) => value,
        Err(transient) if transient || call.attempt().unwrap_or(1) > 1 => {
            return MutationAttempt::retry(
                problem(
                    FailureKind::Authentication,
                    "credentials unavailable for document read-back",
                ),
                0.0,
            );
        }
        Err(_) => {
            return failed(
                "defect",
                FailureKind::Authentication,
                "connection credentials unavailable",
                Receipt::default(),
            );
        }
    };
    let query = form_urlencoded::Serializer::new(String::new())
        .append_pair(
            "fields",
            "documentId,revisionId,tabs(tabProperties/tabId,documentTab/body)",
        )
        .append_pair("includeTabsContent", "true")
        .append_pair("suggestionsViewMode", "SUGGESTIONS_INLINE")
        .finish();
    let path = format!("/{}?{query}", edit.document_id());
    let mut rejected = None;
    loop {
        let response = match session.send(call, &path, None) {
            Ok(value) => value,
            Err(kind) => return MutationAttempt::retry(problem(kind, "provider unavailable"), 0.0),
        };
        let receipt = session.receipt(
            call,
            &response,
            if response.success() && response.body.is_some() {
                edit.document_id()
            } else {
                ""
            },
        );
        if response.retryable() {
            return MutationAttempt::retry(
                problem(response.kind(), "document read temporarily unavailable"),
                response.delay,
            );
        }
        if !response.success() {
            return failed(
                if response.status == 404 {
                    "notFound"
                } else {
                    "providerRejected"
                },
                response.kind(),
                "provider rejected read",
                receipt,
            );
        }
        let Some(bytes) = response.body else {
            return failed(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "document response exceeds the configured limit",
                receipt,
            );
        };
        let Ok(doc) = document::Document::decode(&bytes) else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "invalid document response",
                receipt,
            );
        };
        if doc.revision_id.is_empty() {
            return failed(
                "providerRejected",
                FailureKind::Authorization,
                "connection cannot edit document",
                receipt,
            );
        }
        let Ok(body) = body_text(&doc) else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "invalid document body",
                receipt,
            );
        };
        let mut output = edit.output(&doc.revision_id, false);
        if !session.safe_output(&output) {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "invalid document identity",
                receipt,
            );
        }
        if doc.revision_id != edit.revision() {
            output.was_already_applied = edit.held(&body);
            if output.was_already_applied {
                return MutationAttempt::branch(edit.applied(), output, receipt, None);
            }
            return MutationAttempt::branch(
                "revisionChanged",
                output,
                receipt,
                Some(problem(
                    FailureKind::Conflict,
                    "document changed after the required revision",
                )),
            );
        }
        if let Some(receipt) = rejected {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "provider rejected the update at the required revision",
                receipt,
            );
        }
        output.missing_placeholders = edit.missing(&body);
        if !output.missing_placeholders.is_empty() {
            if !session.safe_output(&output) {
                return failed(
                    "defect",
                    FailureKind::Validation,
                    "invalid placeholder input",
                    Receipt::default(),
                );
            }
            return MutationAttempt::branch(
                "placeholderNotFound",
                output,
                Receipt::default(),
                Some(problem(
                    FailureKind::Validation,
                    "a requested placeholder is missing",
                )),
            );
        }
        let Ok(batch) = edit.batch(&doc, &body) else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "invalid document edit range",
                receipt,
            );
        };
        if batch["requests"].as_array().is_some_and(Vec::is_empty) {
            output.was_already_applied = true;
            return MutationAttempt::branch(edit.applied(), output, receipt, None);
        }
        let encoded = serde_json::to_vec(&batch).expect("JSON batch is serializable");
        let update_path = format!("/{}:batchUpdate", edit.document_id());
        let update = match session.send(call, &update_path, Some(&encoded)) {
            Ok(value) => value,
            Err(kind) => {
                return MutationAttempt::retry(
                    problem(kind, "update outcome unknown; read the revision again"),
                    0.0,
                );
            }
        };
        let receipt = session.receipt(call, &update, edit.document_id());
        if update.success() {
            let Some(bytes) = update.body else {
                return MutationAttempt::retry(
                    problem(
                        FailureKind::Transport,
                        "update response exceeds the configured limit",
                    ),
                    0.0,
                );
            };
            if let Some(value) = decode_update(&edit, &bytes)
                && session.safe_output(&value)
            {
                return MutationAttempt::branch(edit.applied(), value, receipt, None);
            }
            return MutationAttempt::retry(
                problem(
                    FailureKind::Protocol,
                    "invalid update response; read the revision again",
                ),
                0.0,
            );
        }
        if update.retryable() {
            return MutationAttempt::retry(
                problem(update.kind(), "provider temporarily rejected the update"),
                update.delay,
            );
        }
        match update.status {
            400 => rejected = Some(receipt),
            404 => {
                return failed(
                    "notFound",
                    FailureKind::NotFound,
                    "document not found",
                    receipt,
                );
            }
            401 | 403 | 411 | 413 | 414 | 415 | 422 => {
                return failed(
                    "providerRejected",
                    update.kind(),
                    "provider rejected update",
                    receipt,
                );
            }
            _ => {
                return MutationAttempt::retry(
                    problem(
                        update.kind(),
                        "unknown update outcome; read the revision again",
                    ),
                    0.0,
                );
            }
        }
    }
}

#[derive(serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct UpdateResponse {
    #[serde(rename = "documentId")]
    _document_id: Option<String>,
    replies: Option<Vec<UpdateReply>>,
    write_control: Option<WriteControl>,
}
#[derive(serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct WriteControl {
    required_revision_id: Option<String>,
}
#[derive(serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct UpdateReply {
    replace_all_text: Option<ReplacementCount>,
}
#[derive(serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ReplacementCount {
    occurrences_changed: Option<i64>,
}

fn decode_update(edit: &Edit<'_>, bytes: &[u8]) -> Option<DocumentEditOutput> {
    let object: serde_json::Map<String, serde_json::Value> = serde_json::from_slice(bytes).ok()?;
    if object
        .get("writeControl")
        .is_some_and(|field| !field.is_null() && !field.is_object())
    {
        return None;
    }
    if let Some(items) = object.get("replies").and_then(serde_json::Value::as_array)
        && items.iter().any(|reply| {
            !reply.is_object()
                || reply
                    .get("replaceAllText")
                    .is_some_and(|field| !field.is_null() && !field.is_object())
        })
    {
        return None;
    }
    let response: UpdateResponse =
        serde_json::from_value(serde_json::Value::Object(object)).ok()?;
    let revision = response
        .write_control
        .and_then(|control| control.required_revision_id)
        .unwrap_or_default();
    let mut output = edit.output(&revision, false);
    if let Edit::Replace(input) = edit
        && input.target == "placeholders"
        && let Some(replies) = response.replies
        && !replies.is_empty()
    {
        output.replacements = input
            .placeholders
            .iter()
            .enumerate()
            .map(|(index, item)| PlaceholderReplacementResult {
                placeholder: item.placeholder.clone(),
                occurrences_changed: replies
                    .get(index)
                    .and_then(|r| r.replace_all_text.as_ref()?.occurrences_changed)
                    .unwrap_or(0),
            })
            .collect();
    }
    Some(output)
}

/// Revision-guarded append_text mutation for the first tab of a Google document.
pub struct AppendTextOperation {
    client: DocsClient,
}

impl DocsClient {
    /// Bind the AppendText operation to this Google Docs client.
    pub fn append_text(&self) -> AppendTextOperation {
        AppendTextOperation {
            client: self.clone(),
        }
    }
}
impl Mutation for AppendTextOperation {
    type Input = AppendTextInput;
    type Output = DocumentEditOutput;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::AppendText::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        run_edit(&self.client.connection, call, Edit::Append(input))
    }
}

/// Configure a AppendText Step with its input mapper, Google connection, and branch targets.
pub fn new_append_text_step<I>(
    config: MutationStepConfig<I, AppendTextOperation>,
) -> Result<MutationStep<I, AppendTextOperation>, ValidationError> {
    if config.connection.provider != "google" {
        return Err(ValidationError::new(
            "Google Docs requires a Google connection",
        ));
    }
    MutationStep::new(config)
}

/// Revision-guarded replace_document_text mutation for the first tab of a Google document.
pub struct ReplaceDocumentTextOperation {
    client: DocsClient,
}

impl DocsClient {
    /// Bind the ReplaceDocumentText operation to this Google Docs client.
    pub fn replace_document_text(&self) -> ReplaceDocumentTextOperation {
        ReplaceDocumentTextOperation {
            client: self.clone(),
        }
    }
}
impl Mutation for ReplaceDocumentTextOperation {
    type Input = ReplaceDocumentTextInput;
    type Output = DocumentEditOutput;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::ReplaceDocumentText::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        run_edit(&self.client.connection, call, Edit::Replace(input))
    }
}

/// Configure a ReplaceDocumentText Step with its input mapper, Google connection, and branch targets.
pub fn new_replace_document_text_step<I>(
    config: MutationStepConfig<I, ReplaceDocumentTextOperation>,
) -> Result<MutationStep<I, ReplaceDocumentTextOperation>, ValidationError> {
    if config.connection.provider != "google" {
        return Err(ValidationError::new(
            "Google Docs requires a Google connection",
        ));
    }
    MutationStep::new(config)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn malformed_update_acknowledgments_are_never_accepted() {
        let input = AppendTextInput::default();
        let edit = Edit::Append(&input);
        for body in [
            r#"[]"#,
            r#"{"writeControl":[]}"#,
            r#"{"replies":[[]]}"#,
            r#"{"replies":[{"replaceAllText":[]}]}"#,
            r#"{"replies":"bad"}"#,
        ] {
            assert!(decode_update(&edit, body.as_bytes()).is_none(), "{body}");
        }
        assert!(decode_update(&edit, b"{}").is_some());
    }
}
