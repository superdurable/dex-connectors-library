// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    client::{ReadError, Session, WriteOutcome, status_kind},
    generated_definitions::CreatePage,
    page::{PageIdentity, PageWire, is_zero, validate_title},
    search::{valid_id, valid_space_key},
    written_body,
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, Rfc3339NanoTimestamp,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{
    sync::Arc,
    time::{Duration, SystemTime, UNIX_EPOCH},
};

const OPERATION: &str = "createPage";
const SETTLE_DELAY: f64 = 5.0;

/// Publish a page. Provide exactly one of the space ID and the space key.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreatePageInput {
    /// Numeric ID of the destination space.
    pub space_id: String,
    /// Destination space key, such as OPS. The connector looks up its numeric ID.
    pub space_key: String,
    /// Numeric ID of the parent page in this space. Blank uses the space homepage.
    pub parent_page_id: String,
    /// One-line page title, up to 255 characters, unique within the space.
    pub title: String,
    /// Page body, up to 262,144 characters.
    pub body: String,
    /// Input format, either markdown or plainText. Blank reads Markdown.
    pub body_format: String,
}

/// Identifies the created page or the existing page on a title conflict.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct CreatePageOutput {
    /// Numeric page ID, when a page was found.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub page_id: String,
    /// Requested page title.
    pub title: String,
    /// Numeric space ID, including resolved keys.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub space_id: String,
    /// Requested space key, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub space_key: String,
    /// Numeric ID of the parent page, when present.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub parent_page_id: String,
    /// Current page version, or zero if a page was not found.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub version_number: i64,
    /// HTTPS URL to the page, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub web_url: String,
    /// Whether reading the page by title confirmed this Step's write.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_confirmed_by_title_lookup: bool,
}

/// Publishes a Confluence page and reconciles a repeated write by title.
pub struct CreatePageOperation(Arc<Client>);

impl Client {
    /// Bind the createPage Mutation.
    pub fn create_page(self: &Arc<Self>) -> CreatePageOperation {
        CreatePageOperation(self.clone())
    }
}

/// Bind createPage to a Dex Step and an Atlassian connection.
pub fn new_create_page_step<Input>(
    config: MutationStepConfig<Input, CreatePageOperation>,
) -> Result<MutationStep<Input, CreatePageOperation>, ValidationError> {
    if config.connection.provider != "atlassian" {
        return Err(ValidationError::new(
            "Confluence connection provider differs",
        ));
    }
    MutationStep::new(config)
}

impl Mutation for CreatePageOperation {
    type Input = CreatePageInput;
    type Output = CreatePageOutput;

    fn definition(&self) -> MutationDefinition {
        CreatePage::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let mut requested = CreatePageOutput {
            space_id: input.space_id.trim().into(),
            space_key: input.space_key.trim().into(),
            parent_page_id: input.parent_page_id.trim().into(),
            title: input.title.trim().into(),
            ..Default::default()
        };
        let storage = match validate_target(&requested)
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
            Err(error) => return resolve_error(requested, error),
        };
        if requested.space_id.is_empty() {
            match self.resolve_space_id(call, &mut session, &requested.space_key) {
                Ok(space_id) => requested.space_id = space_id,
                Err(error) => return resolve_error(requested, error),
            }
        }
        let now = SystemTime::now();
        let mut earliest_send = call.first_attempt_at().map_or(now, |time| time.min(now));
        let earlier_dispatch = read_dispatch_checkpoint(call);
        if let EarlierDispatch::Possible(Some(sent_at)) = earlier_dispatch {
            earliest_send = earliest_send.min(sent_at);
        }
        let creation = PageCreation {
            comparison: written_body::comparison(&storage),
            earliest_send_unix_millis: unix_millis(earliest_send),
            earliest_nanos: Rfc3339NanoTimestamp::from_system_time_utc(earliest_send)
                .unix_nanoseconds()
                - 60_000_000_000,
            requested,
        };
        self.publish(call, &mut session, creation, storage, earlier_dispatch)
    }
}

/// What an earlier attempt's checkpoint says about a page create it may have sent.
#[derive(Clone, Copy)]
enum EarlierDispatch {
    /// No checkpoint, so no earlier attempt sent the create.
    Absent,
    /// An earlier attempt may have sent the create, at this time when the checkpoint is readable.
    Possible(Option<SystemTime>),
}

/// Reads an earlier attempt's send time; an unreadable checkpoint still counts as a possible send.
fn read_dispatch_checkpoint(call: &Call<'_>) -> EarlierDispatch {
    match call.last_heartbeat_value() {
        Ok(None) => EarlierDispatch::Absent,
        Ok(Some(checkpoint)) => EarlierDispatch::Possible(
            checkpoint
                .get("dispatchedAtUnixMilli")
                .and_then(Value::as_u64)
                .filter(|millis| *millis > 0)
                .map(|millis| UNIX_EPOCH + Duration::from_millis(millis)),
        ),
        Err(_) => EarlierDispatch::Possible(None),
    }
}

fn unix_millis(time: SystemTime) -> i128 {
    Rfc3339NanoTimestamp::from_system_time_utc(time).unix_nanoseconds() / 1_000_000
}

impl CreatePageOperation {
    fn publish(
        &self,
        call: &Call<'_>,
        session: &mut Session,
        creation: PageCreation,
        storage: String,
        earlier_dispatch: EarlierDispatch,
    ) -> MutationAttempt<CreatePageOutput> {
        // An earlier attempt may have sent the create. Check the title before another send.
        if let EarlierDispatch::Possible(_) = earlier_dispatch {
            let (lookup, receipt) = self.find_by_title(call, session, &creation.requested);
            if let Some(attempt) = creation.reconcile(lookup, receipt) {
                return attempt;
            }
        }
        if call
            .record_heartbeat_value(
                json!({"dispatchedAtUnixMilli": creation.earliest_send_unix_millis}),
            )
            .is_err()
        {
            return retry(
                FailureKind::Availability,
                "The create checkpoint could not be recorded, so nothing was sent to Confluence",
                0.0,
            );
        }

        let mut body = json!({
            "spaceId": creation.requested.space_id,
            "title": creation.requested.title,
            "status": "current",
            "body": {"representation": "storage", "value": storage},
        });
        if !creation.requested.parent_page_id.is_empty() {
            body["parentId"] = json!(creation.requested.parent_page_id);
        }
        let (cause, delay) = match self.0.write(
            call,
            session,
            "POST",
            "/wiki/api/v2/pages",
            body.to_string().as_bytes(),
            None,
        ) {
            WriteOutcome::Accepted(page, receipt) => {
                let page = page.and_then(|page| {
                    serde_json::from_value::<PageWire>(page).map_err(|_| FailureKind::Protocol)
                });
                match page.and_then(|page| page.identity("").ok_or(FailureKind::Protocol)) {
                    Ok(identity) => return creation.page_result(identity, false, receipt, None),
                    Err(kind) => (kind, SETTLE_DELAY),
                }
            }
            WriteOutcome::NotApplied(kind, delay) => {
                // A lost clear keeps the checkpoint, so the next attempt looks up the title first.
                let _ = call.clear_heartbeat_value();
                return retry(kind, "Confluence did not create the page", delay);
            }
            WriteOutcome::Refused(status, receipt) => {
                let kind = status_kind(status);
                if status == 400 {
                    let (lookup, read_receipt) =
                        self.find_by_title(call, session, &creation.requested);
                    if let Some(attempt) = creation.reconcile(lookup, read_receipt) {
                        return attempt;
                    }
                }
                let selected = if status == 404 {
                    "notFound"
                } else {
                    "providerRejected"
                };
                return branch(
                    selected,
                    creation.requested,
                    kind,
                    "Confluence rejected the page create",
                    receipt,
                );
            }
            WriteOutcome::Ambiguous(kind, delay) => (kind, delay),
        };
        let (lookup, receipt) = self.find_by_title(call, session, &creation.requested);
        if let Ok(Some(page)) = lookup {
            return creation.report_lookup(page, receipt);
        }
        retry(
            cause,
            "The outcome of the Confluence page create is unknown",
            delay.max(SETTLE_DELAY),
        )
    }

    fn resolve_space_id(
        &self,
        call: &Call<'_>,
        session: &mut Session,
        key: &str,
    ) -> Result<String, ReadError> {
        let query = form_urlencoded::Serializer::new(String::new())
            .append_pair("keys", key)
            .append_pair("limit", "1")
            .finish();
        let reply = self
            .0
            .get(call, session, &format!("/wiki/api/v2/spaces?{query}"))?;
        let list: SpaceList =
            serde_json::from_value(reply.document?).map_err(|_| ReadError::malformed())?;
        list.results
            .unwrap_or_default()
            .into_iter()
            .find(|space| space.key.eq_ignore_ascii_case(key) && valid_id(&space.id))
            .map(|space| space.id)
            .ok_or(ReadError::Branch(
                "notFound",
                FailureKind::NotFound,
                "Confluence space was not found",
            ))
    }

    fn find_by_title(
        &self,
        call: &Call<'_>,
        session: &mut Session,
        target: &CreatePageOutput,
    ) -> (Result<Option<PageLookup>, ReadError>, Receipt) {
        let query = form_urlencoded::Serializer::new(String::new())
            .append_pair("body-format", "storage")
            .append_pair("limit", "5")
            .append_pair("space-id", &target.space_id)
            .append_pair("title", &target.title)
            .finish();
        match self
            .0
            .get(call, session, &format!("/wiki/api/v2/pages?{query}"))
        {
            Ok(reply) => {
                let receipt = reply.receipt();
                (
                    reply
                        .document
                        .and_then(|page_list| decode_lookup(page_list, target)),
                    receipt,
                )
            }
            Err(error) => (Err(error), Receipt::default()),
        }
    }
}

struct PageCreation {
    requested: CreatePageOutput,
    comparison: Option<String>,
    earliest_send_unix_millis: i128,
    earliest_nanos: i128,
}

impl PageCreation {
    fn reconcile(
        &self,
        lookup: Result<Option<PageLookup>, ReadError>,
        receipt: Receipt,
    ) -> Option<MutationAttempt<CreatePageOutput>> {
        match lookup {
            Ok(Some(page)) => Some(self.report_lookup(page, receipt)),
            Ok(None) => None,
            Err(ReadError::Branch(_, FailureKind::NotFound, message)) => Some(branch(
                "notFound",
                self.requested.clone(),
                FailureKind::NotFound,
                message,
                receipt,
            )),
            Err(ReadError::Branch("providerRejected", _, _)) => None,
            Err(ReadError::Retry(kind, message, delay)) => {
                Some(retry(kind, message, delay.max(SETTLE_DELAY)))
            }
            Err(ReadError::Branch(_, kind, message)) => Some(retry(kind, message, SETTLE_DELAY)),
        }
    }

    fn report_lookup(
        &self,
        page: PageLookup,
        receipt: Receipt,
    ) -> MutationAttempt<CreatePageOutput> {
        let is_ours = page
            .wire
            .created_at()
            .is_some_and(|time| time.unix_nanoseconds() >= self.earliest_nanos)
            && (self.requested.parent_page_id.is_empty()
                || page.identity.parent_id == self.requested.parent_page_id)
            && self.comparison.as_ref().is_some_and(|text| {
                page.wire
                    .storage()
                    .and_then(written_body::comparison)
                    .as_ref()
                    == Some(text)
            });
        let conflict = (!is_ours).then(|| {
            failure(
                FailureKind::Conflict,
                "Another Confluence page already has this title",
            )
        });
        self.page_result(page.identity, is_ours, receipt, conflict)
    }

    fn page_result(
        &self,
        identity: PageIdentity,
        confirmed: bool,
        mut receipt: Receipt,
        conflict: Option<Failure>,
    ) -> MutationAttempt<CreatePageOutput> {
        let output = CreatePageOutput {
            page_id: identity.id,
            space_id: identity.space_id,
            parent_page_id: identity.parent_id,
            version_number: identity.version_number,
            web_url: identity.web_url,
            is_confirmed_by_title_lookup: confirmed,
            ..self.requested.clone()
        };
        receipt.provider_object_id.clone_from(&output.page_id);
        MutationAttempt::branch(
            if conflict.is_some() {
                "titleConflict"
            } else {
                "created"
            },
            output,
            receipt,
            conflict,
        )
    }
}

#[derive(Deserialize)]
struct SpaceList {
    results: Option<Vec<Space>>,
}

#[derive(Deserialize)]
struct Space {
    #[serde(default)]
    id: String,
    #[serde(default)]
    key: String,
}

#[derive(Deserialize)]
struct PageList {
    results: Option<Vec<PageWire>>,
    #[serde(rename = "_links")]
    links: Option<ListLinks>,
}

#[derive(Deserialize)]
struct ListLinks {
    base: Option<String>,
}

struct PageLookup {
    wire: PageWire,
    identity: PageIdentity,
}

fn decode_lookup(
    document: Value,
    target: &CreatePageOutput,
) -> Result<Option<PageLookup>, ReadError> {
    let list: PageList = serde_json::from_value(document).map_err(|_| ReadError::malformed())?;
    let pages = list.results.unwrap_or_default();
    if pages.len() > 5 {
        return Err(ReadError::malformed());
    }
    let base = list.links.and_then(|links| links.base).unwrap_or_default();
    for wire in pages {
        let identity = wire.identity(&base).ok_or_else(ReadError::malformed)?;
        if identity.title == target.title && identity.space_id == target.space_id {
            return Ok(Some(PageLookup { wire, identity }));
        }
    }
    Ok(None)
}

fn validate_target(target: &CreatePageOutput) -> Result<(), &'static str> {
    if target.space_id.is_empty() == target.space_key.is_empty() {
        return Err("Set exactly one of spaceId and spaceKey");
    }
    if !target.space_id.is_empty() && !valid_id(&target.space_id) {
        return Err("spaceId must be a numeric Confluence space ID");
    }
    if !target.space_key.is_empty() && !valid_space_key(&target.space_key) {
        return Err("spaceKey must be a space key such as OPS");
    }
    if !target.parent_page_id.is_empty() && !valid_id(&target.parent_page_id) {
        return Err("parentPageId must be a numeric Confluence page ID");
    }
    validate_title(&target.title)
}

fn resolve_error(output: CreatePageOutput, error: ReadError) -> MutationAttempt<CreatePageOutput> {
    match error {
        ReadError::Retry(kind, message, delay) => retry(kind, message, delay),
        ReadError::Branch(branch_id, kind, message) => {
            let selected = match (branch_id, kind) {
                ("defect", _) => "defect",
                (_, FailureKind::NotFound) => "notFound",
                _ => "providerRejected",
            };
            branch(selected, output, kind, message, Receipt::default())
        }
    }
}

fn branch(
    selected: &str,
    output: CreatePageOutput,
    kind: FailureKind,
    message: &str,
    receipt: Receipt,
) -> MutationAttempt<CreatePageOutput> {
    MutationAttempt::branch(selected, output, receipt, Some(failure(kind, message)))
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> MutationAttempt<CreatePageOutput> {
    MutationAttempt::retry(failure(kind, message), delay)
}

fn failure(kind: FailureKind, message: &str) -> Failure {
    Failure::new(kind, "confluence", OPERATION, message)
}
