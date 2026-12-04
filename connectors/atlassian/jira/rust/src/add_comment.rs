// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    adf::document_from_text,
    fenced_write::{
        CALL_PROPERTY, FencedMutation, ReadBack, ReadBackRetry, decode, invoke_fenced,
        validation_defect,
    },
    generated_definitions::AddComment,
    issue::{NUMERIC_ID, issue_id_or_key, jira_time},
    queries::check_provider,
};
use dex_connectors_sdk::{
    Call, CallId, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition, MutationStep,
    MutationStepConfig, Receipt, Rfc3339NanoTimestamp, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::json;
use std::sync::Arc;

/// One plain-text comment to add to a Jira issue.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AddCommentInput {
    /// Issue key such as OPS-441 or a numeric issue ID.
    pub issue_id_or_key: String,
    /// Up to 32767 characters. Blank lines split paragraphs and other breaks are preserved.
    pub body: String,
}

/// Jira's stored comment identity or the original issue for a non-success branch.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AddCommentOutput {
    /// Requested issue key or ID.
    pub issue_id_or_key: String,
    /// Numeric ID of the stored comment. Empty if the write was not confirmed.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub comment_id: String,
    /// Atlassian account ID of the author, when supplied by Jira.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub author_account_id: String,
    /// Creation time in UTC. The zero timestamp means Jira supplied no usable time.
    pub created_at: Rfc3339NanoTimestamp,
    /// Sorted Jira field IDs from a confirmed write refusal.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub rejected_field_ids: Vec<String>,
}

/// A fenced Jira comment Mutation. Uses the Call ID property to reconcile retries.
pub struct AddCommentOperation(Arc<Client>);

impl Client {
    /// Bind the addComment Mutation to this Jira connection.
    pub fn add_comment(self: &Arc<Self>) -> AddCommentOperation {
        AddCommentOperation(self.clone())
    }
}

/// Bind addComment to a Dex Step with an Atlassian connection.
pub fn new_add_comment_step<Input>(
    config: MutationStepConfig<Input, AddCommentOperation>,
) -> Result<MutationStep<Input, AddCommentOperation>, ValidationError> {
    check_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

type Attempt = MutationAttempt<AddCommentOutput>;

impl Mutation for AddCommentOperation {
    type Input = AddCommentInput;
    type Output = AddCommentOutput;

    fn definition(&self) -> MutationDefinition {
        AddComment::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> Attempt {
        let mut output = AddCommentOutput {
            issue_id_or_key: input.issue_id_or_key.clone(),
            ..Default::default()
        };
        let Some(issue) = issue_id_or_key(&input.issue_id_or_key) else {
            return validation_defect::<AddCommentOutput>(
                output,
                "Jira issueIdOrKey must be an issue key or numeric ID",
            );
        };
        output.issue_id_or_key = issue.into();
        let document = match document_from_text(&input.body, "body", true) {
            Ok(document) => document,
            Err(message) => return validation_defect::<AddCommentOutput>(output, message),
        };
        invoke_fenced(
            &self.0,
            call,
            self.definition().step_defaults.execute_method_timeout,
            output,
            json!({"body": document}),
        )
    }
}

impl FencedMutation for AddCommentOutput {
    type Resource = Comment;
    const OPERATION: &str = "addComment";
    const SUBJECT: &str = "comment";
    const NOT_FOUND_BRANCH: &str = "notFound";

    fn write_path(&self) -> String {
        format!("/issue/{}/comment", self.issue_id_or_key)
    }

    fn provider_id(comment: &Comment) -> &str {
        &comment.id
    }

    fn can_complete(_: &Comment) -> bool {
        true
    }

    fn rejected_field_ids(&mut self) -> &mut Vec<String> {
        &mut self.rejected_field_ids
    }

    fn find(
        &self,
        read_back: &mut ReadBack<'_, '_>,
        provider_id: &str,
    ) -> Result<Option<Comment>, ReadBackRetry> {
        if !provider_id.is_empty() {
            if !NUMERIC_ID.is_match(provider_id) {
                return Ok(None);
            }
            let path = format!("{}/{provider_id}?expand=properties", self.write_path());
            let candidate = decode::<Comment>(read_back.read("GET", &path, None)?)
                .filter(|comment| comment.id == provider_id);
            return match candidate {
                Some(comment) if confirms(read_back, &comment)? => Ok(Some(comment)),
                _ => Ok(None),
            };
        }
        let path = format!(
            "{}?expand=properties&maxResults=50&orderBy=-created",
            self.write_path()
        );
        let Some(page) = decode::<CommentPage>(read_back.read("GET", &path, None)?) else {
            return Ok(None);
        };
        for candidate in page.comments.unwrap_or_default() {
            if NUMERIC_ID.is_match(&candidate.id) && confirms(read_back, &candidate)? {
                return Ok(Some(candidate));
            }
        }
        Ok(None)
    }

    fn complete(mut self, comment: Comment, mut receipt: Receipt) -> Attempt {
        receipt.provider_object_id = comment.id.clone();
        self.comment_id = comment.id;
        self.author_account_id = comment
            .author
            .and_then(|author| author.account_id)
            .unwrap_or_default();
        self.created_at = jira_time(comment.created.as_deref()).unwrap_or_default();
        MutationAttempt::branch("added", self, receipt, None)
    }
}

fn confirms(read_back: &mut ReadBack<'_, '_>, candidate: &Comment) -> Result<bool, ReadBackRetry> {
    let properties = candidate.properties.as_deref().unwrap_or_default();
    if !properties.is_empty() {
        return Ok(properties
            .iter()
            .any(|property| property.key == CALL_PROPERTY && read_back.matches(&property.value)));
    }
    let path = format!("/comment/{}/properties/{CALL_PROPERTY}", candidate.id);
    read_back.has_property(&path)
}

#[derive(Default, Deserialize)]
#[serde(default)]
pub(crate) struct Comment {
    id: String,
    created: Option<String>,
    author: Option<CommentAuthor>,
    properties: Option<Vec<Property>>,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct CommentAuthor {
    account_id: Option<String>,
}

#[derive(Deserialize)]
struct CommentPage {
    comments: Option<Vec<Comment>>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct Property {
    key: String,
    value: String,
}
