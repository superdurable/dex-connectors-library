// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Page, PropertyValue,
    client::{ID, OperationFailure, ProviderSession, Response},
    data_source::DataSourceSelection,
    generated_definitions,
    properties::{encode_properties, encode_rich_text},
    queries::require_notion,
    records::{PageRecord, parse_id},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
    singledispatch::{DecisionKind, Fence, FenceError},
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{collections::BTreeMap, sync::Arc};

const OPERATION: &str = "createPage";
const BODY_CHARACTER_LIMIT: usize = 50_000;

/// Properties and optional plain-text body for a new Notion database row.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreatePageInput {
    /// Target data source ID. In Notion, open Manage data sources to copy it.
    pub data_source_id: String,
    /// Alternative database ID or link. The database must have exactly one data source.
    pub database_id: String,
    /// Up to 100 property values. Omitted properties keep their defaults.
    pub properties: BTreeMap<String, PropertyValue>,
    /// Optional body, up to 50,000 characters. Blank lines separate up to 100 plain-text paragraphs.
    pub body_text: String,
}

/// The data source and any page ID and page record that Notion returned or confirmed.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreatePageOutput {
    /// Data source when resolved.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub data_source_id: String,
    /// Page ID when Notion identifies the accepted page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub page_id: String,
    /// Created page when its ID and content could be confirmed.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub page: Option<Page>,
    /// Notion returned a saved page ID with a 503 during this attempt.
    #[serde(skip_serializing_if = "is_false")]
    pub confirmed_after_timeout: bool,
}

impl Client {
    /// Bind the create-page Mutation to this client's Notion connection.
    pub fn create_page(self: &Arc<Self>) -> CreatePageOperation {
        CreatePageOperation(self.clone())
    }
}

/// Create a row with a durable send cap. When Notion returns an ID, confirm it by reading the page.
pub struct CreatePageOperation(Arc<Client>);

impl Mutation for CreatePageOperation {
    type Input = CreatePageInput;
    type Output = CreatePageOutput;

    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreatePage::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        self.create(call, input)
    }
}

impl CreatePageOperation {
    fn create(&self, call: &Call<'_>, input: &CreatePageInput) -> CreateAttemptResult {
        let empty = CreatePageOutput::default;
        let Ok(fence) = Fence::new(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return OperationFailure::branch("defect", FailureKind::LocalDefect)
                .with_message("Notion page dispatch could not be initialized")
                .mutation(OPERATION, empty());
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return retry(
                FailureKind::Availability,
                0.0,
                "Notion dispatch checkpoint could not be read",
            );
        }
        if let Some(id) = decision
            .marker
            .as_ref()
            .map(|marker| marker.provider_id.as_str())
            .filter(|id| !id.is_empty())
        {
            return match parse_id(id) {
                Some(id) => self.read_saved_page(call, &id),
                None => uncertain(
                    empty(),
                    FailureKind::Protocol,
                    Receipt::default(),
                    "Notion page checkpoint contains an invalid ID",
                ),
            };
        }
        if decision.kind == DecisionKind::ReadBackRequired {
            return uncertain(
                empty(),
                FailureKind::Protocol,
                Receipt::default(),
                "Notion page creations reached the send cap without a confirmable page ID",
            );
        }
        let attempt = CreateSend {
            fence: &fence,
            has_earlier_send: decision.prior_send_upper_bound > 0,
            may_resend: decision.prior_send_upper_bound + 1 < call.max_sends(),
        };
        let request = match CreateRequest::new(input) {
            Ok(request) => request,
            Err(failure) => return failure.mutation(OPERATION, empty()),
        };
        let session = match self.0.open_create(call) {
            Ok(session) => session,
            Err(failure) => return attempt.before_send_failure(failure, true),
        };
        let data_source_id = match request.selection.resolve(&session) {
            Ok(id) => id,
            Err(failure) => return attempt.before_send_failure(failure, false),
        };
        let request = match session.create_request(request_body(
            &data_source_id,
            request.properties,
            request.children,
        )) {
            Ok(request) => request,
            Err(failure) if attempt.has_earlier_send => {
                return failure.uncertain(
                    OPERATION,
                    CreatePageOutput {
                        data_source_id,
                        ..empty()
                    },
                );
            }
            Err(failure) => {
                return failure.mutation(
                    OPERATION,
                    CreatePageOutput {
                        data_source_id,
                        ..empty()
                    },
                );
            }
        };
        let output = CreatePageOutput {
            data_source_id,
            ..empty()
        };
        match fence.dispatch(|deadline| session.send_create(&request, deadline)) {
            Ok(Ok((response, problem))) => {
                attempt.handle_response(&session, output, response, problem)
            }
            Ok(Err(error)) if error.is_provably_not_sent() => {
                attempt.unprocessed(FailureKind::Transport, 0.0)
            }
            Ok(Err(_)) => attempt.unknown(output, FailureKind::Transport, 0.0, Receipt::default()),
            Err(FenceError::Checkpoint(_) | FenceError::InsufficientAttemptTime { .. }) => retry(
                FailureKind::Transport,
                0.0,
                "Notion dispatch checkpoint or attempt budget is unavailable",
            ),
            Err(_) => attempt.unknown(output, FailureKind::Protocol, 0.0, Receipt::default()),
        }
    }

    fn read_saved_page(&self, call: &Call<'_>, page_id: &str) -> CreateAttemptResult {
        let output = CreatePageOutput {
            page_id: page_id.into(),
            ..Default::default()
        };
        match self.0.open_create(call) {
            Ok(session) => confirm_page(&session, output, Receipt::default(), true),
            Err(failure) if failure.is_retry() => failure.mutation(OPERATION, output),
            Err(failure) => failure.with_object_id(page_id).uncertain(OPERATION, output),
        }
    }
}

/// Build the Notion Step that creates a database row.
pub fn new_create_page_step<I>(
    config: MutationStepConfig<I, CreatePageOperation>,
) -> Result<MutationStep<I, CreatePageOperation>, ValidationError> {
    require_notion(&config.connection.provider)?;
    MutationStep::new(config)
}

type CreateAttemptResult = MutationAttempt<CreatePageOutput>;

struct CreateSend<'a, 'call> {
    fence: &'a Fence<'call>,
    has_earlier_send: bool,
    may_resend: bool,
}

impl CreateSend<'_, '_> {
    fn before_send_failure(
        &self,
        failure: OperationFailure,
        is_credentials: bool,
    ) -> CreateAttemptResult {
        let output = CreatePageOutput::default();
        if self.has_earlier_send && !failure.is_retry() {
            return failure.uncertain(OPERATION, output);
        }
        if !self.has_earlier_send
            && (is_credentials || failure.is_retry())
            && self.fence.record_not_sent().is_err()
        {
            return retry(
                FailureKind::Availability,
                0.0,
                "Notion dispatch checkpoint could not be recorded",
            );
        }
        failure.mutation(OPERATION, output)
    }

    fn handle_response(
        &self,
        session: &ProviderSession<'_>,
        output: CreatePageOutput,
        response: Response,
        problem: Option<FailureKind>,
    ) -> CreateAttemptResult {
        let receipt = response.receipt("");
        if (200..300).contains(&response.status) {
            return self.accepted(session, output, response, problem, receipt);
        }
        let delay = session.retry_delay(&response);
        let refusal = response.write_refusal();
        if response.status == 429 && refusal.is_none() {
            return self.unprocessed(FailureKind::RateLimit, delay);
        }
        if matches!(
            problem,
            Some(FailureKind::Transport | FailureKind::ResponseTooLarge)
        ) {
            return self.unknown(output, FailureKind::Transport, delay, receipt);
        }
        if response.status == 503
            && let Some(id) =
                parse_id(&response.error_code("/additional_data/committed_resource_id"))
        {
            return self.confirm(session, output, id, receipt, true);
        }
        if let Some((branch, kind)) = refusal {
            if self.has_earlier_send {
                return uncertain(
                    output,
                    kind,
                    receipt,
                    "An earlier Notion attempt may have created the page",
                );
            }
            if self.fence.record_can_resend().is_err() {
                return retry(
                    FailureKind::Availability,
                    0.0,
                    "Notion refusal checkpoint could not be recorded",
                );
            }
            return OperationFailure::with_receipt(branch, kind, receipt)
                .mutation(OPERATION, output);
        }
        let kind = if response.status == 409 {
            FailureKind::Conflict
        } else {
            FailureKind::Availability
        };
        self.unknown(output, kind, delay, receipt)
    }

    fn accepted(
        &self,
        session: &ProviderSession<'_>,
        output: CreatePageOutput,
        response: Response,
        problem: Option<FailureKind>,
        receipt: Receipt,
    ) -> CreateAttemptResult {
        if let Some(kind) = problem {
            return uncertain(
                output,
                kind,
                receipt,
                "Notion accepted the page but its response is unusable",
            );
        }
        if let Some(page) = decode_page(&response.body) {
            // A complete response confirms the page even if the checkpoint write fails.
            let _checkpoint = self.fence.record_provider_id(&page.id);
            return created(output, page, receipt);
        }
        match accepted_page_id(&response.body) {
            Some(id) => self.confirm(session, output, id, receipt, false),
            None => uncertain(
                output,
                FailureKind::Protocol,
                receipt,
                "Notion accepted the page without a confirmable ID",
            ),
        }
    }

    fn confirm(
        &self,
        session: &ProviderSession<'_>,
        mut output: CreatePageOutput,
        page_id: String,
        receipt: Receipt,
        confirmed_after_timeout: bool,
    ) -> CreateAttemptResult {
        let checkpoint_saved = self.fence.record_provider_id(&page_id).is_ok();
        output.page_id = page_id;
        output.confirmed_after_timeout = confirmed_after_timeout;
        confirm_page(session, output, receipt, checkpoint_saved)
    }

    fn unprocessed(&self, kind: FailureKind, delay: f64) -> CreateAttemptResult {
        if self.fence.record_can_resend().is_err() {
            return retry(
                FailureKind::Availability,
                delay,
                "Notion retry checkpoint could not be recorded",
            );
        }
        retry(kind, delay, "Notion did not process the page creation")
    }

    fn unknown(
        &self,
        output: CreatePageOutput,
        kind: FailureKind,
        delay: f64,
        receipt: Receipt,
    ) -> CreateAttemptResult {
        let message = "Notion page creation outcome is unknown";
        if self.may_resend {
            return retry(kind, delay, message);
        }
        uncertain(output, kind, receipt, message)
    }
}

fn confirm_page(
    session: &ProviderSession<'_>,
    mut output: CreatePageOutput,
    mut receipt: Receipt,
    checkpoint_saved: bool,
) -> CreateAttemptResult {
    receipt.provider_object_id.clone_from(&output.page_id);
    let response = session.exchange("GET", &format!("/pages/{}", output.page_id), [], None);
    let page = match response {
        Ok(response) => decode_page(&response.body).filter(|page| page.id == output.page_id),
        Err(failure) if checkpoint_saved && failure.is_retry() => {
            return failure.mutation(OPERATION, output);
        }
        Err(_) => None,
    };
    let Some(page) = page else {
        return uncertain(
            output,
            FailureKind::Protocol,
            receipt,
            "Notion accepted the page but read-back did not confirm it",
        );
    };
    if page.parent.kind == "data_source_id" {
        output.data_source_id.clone_from(&page.parent.id);
    }
    created(output, page, receipt)
}

fn created(mut output: CreatePageOutput, page: Page, mut receipt: Receipt) -> CreateAttemptResult {
    output.page_id.clone_from(&page.id);
    receipt.provider_object_id.clone_from(&page.id);
    output.page = Some(page);
    MutationAttempt::branch("created", output, receipt, None)
}

fn retry(kind: FailureKind, delay: f64, message: &str) -> CreateAttemptResult {
    MutationAttempt::retry(Failure::new(kind, ID, OPERATION, message), delay)
}

fn uncertain(
    output: CreatePageOutput,
    kind: FailureKind,
    receipt: Receipt,
    message: &str,
) -> CreateAttemptResult {
    MutationAttempt::uncertain(output, Failure::new(kind, ID, OPERATION, message), receipt)
}

fn decode_page(body: &[u8]) -> Option<Page> {
    serde_json::from_slice::<PageRecord>(body).ok()?.output()
}

fn accepted_page_id(body: &[u8]) -> Option<String> {
    let value: Value = serde_json::from_slice(body).ok()?;
    if value["object"].as_str() != Some("page") {
        return None;
    }
    parse_id(value["id"].as_str()?)
}

struct CreateRequest {
    selection: DataSourceSelection,
    properties: Value,
    children: Vec<Value>,
}

impl CreateRequest {
    fn new(input: &CreatePageInput) -> Result<Self, OperationFailure> {
        let selection = DataSourceSelection::new(&input.data_source_id, &input.database_id)?;
        let defect = |message| OperationFailure::invalid().with_message(message);
        let properties = encode_properties(&input.properties).map_err(defect)?;
        let children = encode_body(&input.body_text).map_err(defect)?;
        Ok(Self {
            selection,
            properties,
            children,
        })
    }
}

fn request_body(data_source_id: &str, properties: Value, children: Vec<Value>) -> Value {
    let mut body = json!({
        "parent": {"type": "data_source_id", "data_source_id": data_source_id},
        "properties": properties,
    });
    if !children.is_empty() {
        body["children"] = json!(children);
    }
    body
}

fn encode_body(text: &str) -> Result<Vec<Value>, &'static str> {
    if text.chars().count() > BODY_CHARACTER_LIMIT {
        return Err("Notion body text is at most 50,000 characters");
    }
    let text = text.replace("\r\n", "\n");
    let mut remaining = text.trim();
    let mut blocks = Vec::new();
    while !remaining.is_empty() {
        let split = remaining.match_indices('\n').find_map(|(index, _)| {
            let after = remaining[index + 1..].trim_start_matches([' ', '\t']);
            let after = after.strip_prefix('\n')?;
            let after = after.trim_start_matches([' ', '\t', '\n', '\r', '\u{000c}']);
            Some((&remaining[..index], after))
        });
        let (paragraph, after) = split.unwrap_or((remaining, ""));
        let rich_text = encode_rich_text(
            paragraph.trim_end_matches([' ', '\t', '\n']),
            BODY_CHARACTER_LIMIT,
        )?;
        blocks.push(
            json!({"object": "block", "type": "paragraph", "paragraph": {"rich_text": rich_text}}),
        );
        if blocks.len() > 100 {
            return Err("Notion body holds at most 100 paragraphs");
        }
        remaining = after;
    }
    Ok(blocks)
}

fn is_false(value: &bool) -> bool {
    !*value
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn body_preserves_line_breaks_and_splits_blank_lines() {
        let blocks =
            encode_body(" \r\nFirst line\r\nsecond line\r\n \t\r\n  *literal*\n\nthird ").unwrap();
        let paragraphs: Vec<_> = blocks
            .iter()
            .map(|block| {
                block["paragraph"]["rich_text"][0]["text"]["content"]
                    .as_str()
                    .unwrap()
            })
            .collect();
        assert_eq!(
            paragraphs,
            ["First line\nsecond line", "*literal*", "third"]
        );
        assert!(encode_body("\r\n \t").unwrap().is_empty());
        assert!(encode_body(&"💡".repeat(BODY_CHARACTER_LIMIT + 1)).is_err());
        assert!(encode_body(&"paragraph\n\n".repeat(101)).is_err());
    }
}
