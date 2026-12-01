// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    client::{ReadError, Session, WriteOutcome, status_kind},
    generated_definitions::UpdatePage,
    page::{PageIdentity, PageWire, is_zero, validate_title},
    search::valid_id,
    written_body,
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::json;
use sha2::{Digest, Sha256};
use std::{fmt::Write as _, sync::Arc};

const OPERATION: &str = "updatePage";
const SETTLE_DELAY: f64 = 5.0;

/// Replace the title and body of one page with the next version.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdatePageInput {
    /// Numeric Confluence page ID.
    pub page_id: String,
    /// One-line page title, up to 255 characters. Supply the old title to keep it.
    pub title: String,
    /// Complete replacement body, up to 262,144 characters.
    pub body: String,
    /// Input format, either markdown or plainText. Blank reads Markdown.
    pub body_format: String,
    /// Current version plus one. Confluence rejects an already committed version.
    pub next_version_number: i64,
    /// Optional one-line change summary, up to 200 characters.
    pub version_message: String,
}

/// Identifies the saved version or the current version on a conflict.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct UpdatePageOutput {
    /// Requested page ID.
    pub page_id: String,
    /// Requested title.
    pub title: String,
    /// Saved version, or the current version when another writer's edit conflicts.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub version_number: i64,
    /// HTTPS URL to the page, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub web_url: String,
    /// Whether reading page history confirmed this Step's edit.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_confirmed_by_read_back: bool,
}

/// Updates a Confluence page and checks page history after an ambiguous write.
pub struct UpdatePageOperation(Arc<Client>);

impl Client {
    /// Bind the updatePage Mutation.
    pub fn update_page(self: &Arc<Self>) -> UpdatePageOperation {
        UpdatePageOperation(self.clone())
    }
}

/// Bind updatePage to a Dex Step and an Atlassian connection.
pub fn new_update_page_step<Input>(
    config: MutationStepConfig<Input, UpdatePageOperation>,
) -> Result<MutationStep<Input, UpdatePageOperation>, ValidationError> {
    if config.connection.provider != "atlassian" {
        return Err(ValidationError::new(
            "Confluence connection provider differs",
        ));
    }
    MutationStep::new(config)
}

impl Mutation for UpdatePageOperation {
    type Input = UpdatePageInput;
    type Output = UpdatePageOutput;

    fn definition(&self) -> MutationDefinition {
        UpdatePage::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let requested = UpdatePageOutput {
            page_id: input.page_id.trim().into(),
            title: input.title.trim().into(),
            ..Default::default()
        };
        let storage = match validate_update(input, &requested)
            .and_then(|()| written_body::convert(&input.body, &input.body_format))
        {
            Ok(storage) => storage,
            Err(message) => {
                return branch(
                    "defect",
                    requested,
                    FailureKind::Validation,
                    message,
                    Receipt::default(),
                );
            }
        };
        let mut session = match self.0.start_session(call) {
            Ok(session) => session,
            Err(ReadError::Branch(_, kind, message)) => {
                return branch("defect", requested, kind, message, Receipt::default());
            }
            Err(ReadError::Retry(kind, message, delay)) => return retry(kind, message, delay),
        };
        let update = PageUpdate {
            path: format!("/wiki/api/v2/pages/{}", requested.page_id),
            marker: version_marker(&call.idempotency_key),
            requested,
            next_version: input.next_version_number,
        };
        self.write(
            call,
            &mut session,
            update,
            &storage,
            input.version_message.trim(),
        )
    }
}

impl UpdatePageOperation {
    fn write(
        &self,
        call: &Call<'_>,
        session: &mut Session,
        update: PageUpdate,
        storage: &str,
        message: &str,
    ) -> MutationAttempt<UpdatePageOutput> {
        let version_message = if message.is_empty() {
            format!("[{}]", update.marker)
        } else {
            format!("{message} [{}]", update.marker)
        };
        let body = json!({
            "id": update.requested.page_id,
            "title": update.requested.title,
            "status": "current",
            "body": {"representation": "storage", "value": storage},
            "version": {"number": update.next_version, "message": version_message},
        });
        let (cause, delay, is_refused) = match self.0.write(
            call,
            session,
            "PUT",
            &update.path,
            body.to_string().as_bytes(),
            None,
        ) {
            WriteOutcome::Accepted(page, receipt) => {
                let page = page.and_then(|page| {
                    serde_json::from_value::<PageWire>(page).map_err(|_| FailureKind::Protocol)
                });
                match page.and_then(|page| {
                    page.identity("")
                        .filter(|identity| identity.version_number == update.next_version)
                        .ok_or(FailureKind::Protocol)
                }) {
                    Ok(identity) => return update.succeeded(identity, false, receipt),
                    Err(kind) => (kind, SETTLE_DELAY, false),
                }
            }
            WriteOutcome::Refused(400, _) => (FailureKind::Validation, 0.0, true),
            WriteOutcome::Refused(status, receipt) => {
                let selected = if status == 404 {
                    "notFound"
                } else {
                    "providerRejected"
                };
                return update.rejected(
                    selected,
                    status_kind(status),
                    "Confluence rejected the page update",
                    receipt,
                );
            }
            WriteOutcome::NotApplied(kind, delay) => {
                return retry(kind, "Confluence did not update the page", delay);
            }
            WriteOutcome::Ambiguous(kind, delay) => (kind, delay, false),
        };
        let (attempt, receipt) = self.read_back(call, session, &update);
        if let Some(attempt) = attempt {
            return attempt;
        }
        if is_refused {
            return update.rejected(
                "providerRejected",
                cause,
                "Confluence rejected the page update",
                receipt,
            );
        }
        retry(
            cause,
            "The outcome of the Confluence page update is unknown",
            delay.max(SETTLE_DELAY),
        )
    }

    fn read_back(
        &self,
        call: &Call<'_>,
        session: &mut Session,
        update: &PageUpdate,
    ) -> (Option<MutationAttempt<UpdatePageOutput>>, Receipt) {
        let path = format!("{}?body-format=storage", update.path);
        let reply = self.0.get(call, session, &path);
        let mut receipt = reply
            .as_ref()
            .map(|reply| reply.receipt())
            .unwrap_or_default();
        receipt
            .provider_object_id
            .clone_from(&update.requested.page_id);
        let observed = reply.and_then(|reply| reply.document).and_then(|page| {
            let page: PageWire =
                serde_json::from_value(page).map_err(|_| ReadError::malformed())?;
            let identity = page.identity("").ok_or_else(ReadError::malformed)?;
            Ok((identity, page))
        });
        let (identity, page) = match observed {
            Ok(observed) => observed,
            Err(ReadError::Branch(_, FailureKind::NotFound, message)) => {
                return (
                    Some(update.rejected("notFound", FailureKind::NotFound, message, receipt)),
                    Receipt::default(),
                );
            }
            Err(ReadError::Retry(kind, message, delay)) => {
                return (Some(retry(kind, message, delay.max(SETTLE_DELAY))), receipt);
            }
            Err(ReadError::Branch(_, kind, message)) => {
                return (Some(retry(kind, message, SETTLE_DELAY)), receipt);
            }
        };
        let current_version = identity.version_number;
        let requested_version = update.next_version;
        if current_version == requested_version - 1 {
            return (None, receipt);
        }
        let is_ours = if current_version == requested_version {
            page.version_message().contains(&update.marker)
        } else if current_version > requested_version {
            match self.version_message(call, session, update) {
                Ok(message) => message.contains(&update.marker),
                Err(ReadError::Retry(kind, message, delay)) => {
                    return (Some(retry(kind, message, delay)), receipt);
                }
                Err(ReadError::Branch(_, _, _)) => false,
            }
        } else {
            false
        };
        let outcome = if is_ours {
            update.succeeded(identity, true, receipt)
        } else {
            update.conflict(identity, receipt)
        };
        (Some(outcome), Receipt::default())
    }

    fn version_message(
        &self,
        call: &Call<'_>,
        session: &mut Session,
        update: &PageUpdate,
    ) -> Result<String, ReadError> {
        let path = format!("{}/versions/{}", update.path, update.next_version);
        let reply = self.0.get(call, session, &path)?;
        let historical: HistoricalVersion =
            serde_json::from_value(reply.document?).map_err(|_| ReadError::malformed())?;
        if historical.number != update.next_version {
            return Err(ReadError::malformed());
        }
        Ok(historical.message.unwrap_or_default())
    }
}

#[derive(Deserialize)]
struct HistoricalVersion {
    number: i64,
    message: Option<String>,
}

struct PageUpdate {
    path: String,
    marker: String,
    requested: UpdatePageOutput,
    next_version: i64,
}

impl PageUpdate {
    fn succeeded(
        &self,
        identity: PageIdentity,
        is_read_back: bool,
        mut receipt: Receipt,
    ) -> MutationAttempt<UpdatePageOutput> {
        receipt
            .provider_object_id
            .clone_from(&self.requested.page_id);
        let output = UpdatePageOutput {
            version_number: self.next_version,
            web_url: identity.web_url,
            is_confirmed_by_read_back: is_read_back,
            ..self.requested.clone()
        };
        MutationAttempt::branch("updated", output, receipt, None)
    }

    fn conflict(
        &self,
        identity: PageIdentity,
        receipt: Receipt,
    ) -> MutationAttempt<UpdatePageOutput> {
        let output = UpdatePageOutput {
            version_number: identity.version_number,
            web_url: identity.web_url,
            ..self.requested.clone()
        };
        branch(
            "versionConflict",
            output,
            FailureKind::Conflict,
            "The Confluence page is at a different version",
            receipt,
        )
    }

    fn rejected(
        &self,
        selected: &str,
        kind: FailureKind,
        message: &str,
        mut receipt: Receipt,
    ) -> MutationAttempt<UpdatePageOutput> {
        receipt
            .provider_object_id
            .clone_from(&self.requested.page_id);
        branch(selected, self.requested.clone(), kind, message, receipt)
    }
}

fn validate_update(
    input: &UpdatePageInput,
    requested: &UpdatePageOutput,
) -> Result<(), &'static str> {
    if !valid_id(&requested.page_id) {
        return Err("pageId must be a numeric Confluence page ID");
    }
    validate_title(&requested.title)?;
    if input.next_version_number < 2 {
        return Err("nextVersionNumber must be the current version plus one, at least 2");
    }
    let version_message = input.version_message.trim();
    if version_message.chars().count() > 200 {
        return Err("versionMessage cannot exceed 200 characters");
    }
    if version_message
        .bytes()
        .any(|byte| byte < b' ' || byte == 127)
    {
        return Err("versionMessage must be one line without control characters");
    }
    Ok(())
}

fn version_marker(key: &IdempotencyKey) -> String {
    let digest = Sha256::digest(key.as_str().as_bytes());
    let mut marker = String::from("dex:");
    for byte in &digest[..8] {
        write!(&mut marker, "{byte:02x}").expect("writing to a String cannot fail");
    }
    marker
}

fn branch(
    selected: &str,
    output: UpdatePageOutput,
    kind: FailureKind,
    message: &str,
    receipt: Receipt,
) -> MutationAttempt<UpdatePageOutput> {
    MutationAttempt::branch(selected, output, receipt, Some(failure(kind, message)))
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> MutationAttempt<UpdatePageOutput> {
    MutationAttempt::retry(failure(kind, message), delay)
}

fn failure(kind: FailureKind, message: &str) -> Failure {
    Failure::new(kind, "confluence", OPERATION, message)
}
