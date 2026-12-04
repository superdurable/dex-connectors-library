// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    adf::parse_adf,
    client::ReadError,
    document::render_document,
    generated_definitions::GetPage,
    search::{valid_id, web_url},
    storage::parse_storage,
};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    Rfc3339NanoTimestamp, ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

const OPERATION: &str = "getPage";

/// Request one page and choose how its body is returned.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetPageInput {
    /// Numeric Confluence page ID.
    pub page_id: String,
    /// Source representation, either storage or atlas_doc_format. Blank reads storage.
    pub body_representation: String,
    /// Returned format, either markdown or plainText. Blank returns Markdown.
    pub body_format: String,
    /// Maximum returned characters, from 1 through 131,072. Zero selects 32,768.
    pub max_body_characters: i32,
}

/// Current version of a Confluence page.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct PageVersion {
    /// Version number.
    pub number: i64,
    /// Timestamp of this version, or zero when unavailable.
    pub created_at: Rfc3339NanoTimestamp,
    /// Account that saved this version, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub author_account_id: String,
    /// Whether this version was saved without notifications.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_minor_edit: bool,
}

/// Confluence page metadata and its converted body.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Page {
    /// Numeric Confluence page ID.
    pub id: String,
    /// Page title.
    pub title: String,
    /// Confluence status, such as current or archived.
    pub status: String,
    /// Numeric space ID.
    pub space_id: String,
    /// Parent page ID, when present.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub parent_page_id: String,
    /// Account that created the page, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub author_account_id: String,
    /// Page creation time, or zero when unavailable.
    pub created_at: Rfc3339NanoTimestamp,
    /// Current page version.
    pub version: PageVersion,
    /// Converted page text.
    pub body: String,
    /// Format of the returned body.
    pub body_format: String,
    /// Whether the body was cut at the requested character limit.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_body_truncated: bool,
    /// HTTPS link to the page, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub web_url: String,
}

/// Reads and converts a Confluence page.
pub struct GetPageOperation(Arc<Client>);

impl Client {
    /// Bind the getPage Query.
    pub fn get_page(self: &Arc<Self>) -> GetPageOperation {
        GetPageOperation(self.clone())
    }
}

/// Bind getPage to a Dex Step and an Atlassian connection.
pub fn new_get_page_step<Input>(
    config: QueryStepConfig<Input, GetPageOperation>,
) -> Result<QueryStep<Input, GetPageOperation>, ValidationError> {
    if config.connection.provider != "atlassian" {
        return Err(ValidationError::new(
            "Confluence connection provider differs",
        ));
    }
    QueryStep::new(config)
}

impl Query for GetPageOperation {
    type Input = GetPageInput;
    type Output = Page;

    fn definition(&self) -> QueryDefinition {
        GetPage::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Page> {
        let request = match PageRead::new(input) {
            Ok(request) => request,
            Err(message) => {
                return ReadError::Branch("defect", FailureKind::Validation, message).attempt(
                    OPERATION,
                    Page::default(),
                    Receipt::default(),
                );
            }
        };
        let mut session = match self.0.start_session(call) {
            Ok(session) => session,
            Err(error) => return error.attempt(OPERATION, Page::default(), Receipt::default()),
        };
        let path = format!(
            "/wiki/api/v2/pages/{}?body-format={}",
            request.id, request.representation
        );
        let reply = match self.0.get(call, &mut session, &path) {
            Ok(reply) => reply,
            Err(error) => return error.attempt(OPERATION, Page::default(), Receipt::default()),
        };
        let mut receipt = reply.receipt();
        receipt.provider_object_id = request.id.into();
        let document = match reply.document {
            Ok(document) => document,
            Err(error) => {
                let error = match error {
                    ReadError::Branch(_, FailureKind::NotFound, _) => ReadError::Branch(
                        "notFound",
                        FailureKind::NotFound,
                        "Confluence page was not found",
                    ),
                    other => other,
                };
                return error.attempt(OPERATION, Page::default(), receipt);
            }
        };
        match serde_json::from_value::<PageWire>(document)
            .ok()
            .and_then(|page| request.decode(page))
        {
            Some(page) => QueryAttempt::branch("found", page, receipt, None),
            None => ReadError::malformed().attempt(OPERATION, Page::default(), receipt),
        }
    }
}

struct PageRead<'a> {
    id: &'a str,
    representation: &'a str,
    format: &'a str,
    limit: usize,
}

impl<'a> PageRead<'a> {
    fn new(input: &'a GetPageInput) -> Result<Self, &'static str> {
        let id = input.page_id.trim();
        if !valid_id(id) {
            return Err("pageId must be a numeric Confluence ID");
        }
        let representation = match input.body_representation.as_str() {
            "" | "storage" => "storage",
            "atlas_doc_format" => "atlas_doc_format",
            _ => return Err("bodyRepresentation must be storage or atlas_doc_format"),
        };
        let format = match input.body_format.as_str() {
            "" | "markdown" => "markdown",
            "plainText" => "plainText",
            _ => return Err("bodyFormat must be markdown or plainText"),
        };
        let limit = match input.max_body_characters {
            0 => 32_768,
            count @ 1..=131_072 => count as usize,
            _ => return Err("maxBodyCharacters must be between 1 and 131072"),
        };
        Ok(Self {
            id,
            representation,
            format,
            limit,
        })
    }

    fn decode(&self, resource: PageWire) -> Option<Page> {
        let identity = resource.identity("")?;
        let version = resource.version?;
        let created_at = timestamp(resource.created_at);
        let body = resource.body?;
        let blocks = if self.representation == "storage" {
            parse_storage(body.storage?.value.as_deref().unwrap_or(""))?
        } else {
            parse_adf(body.atlas_doc_format?.value.as_deref().unwrap_or(""))?
        };
        let (body, is_body_truncated) =
            render_document(&blocks, self.format == "markdown", self.limit);
        Some(Page {
            id: identity.id,
            space_id: identity.space_id,
            title: identity.title,
            status: resource.status.unwrap_or_default(),
            parent_page_id: identity.parent_id,
            author_account_id: safe_account_id(resource.author_id),
            created_at,
            version: PageVersion {
                number: identity.version_number,
                author_account_id: safe_account_id(version.author_id),
                created_at: timestamp(version.created_at),
                is_minor_edit: version.minor_edit.unwrap_or(false),
            },
            body,
            body_format: self.format.into(),
            is_body_truncated,
            web_url: identity.web_url,
        })
    }
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
pub(crate) struct PageWire {
    id: Option<String>,
    status: Option<String>,
    title: Option<String>,
    space_id: Option<String>,
    parent_id: Option<String>,
    author_id: Option<String>,
    created_at: Option<String>,
    version: Option<VersionWire>,
    body: Option<BodyWire>,
    #[serde(rename = "_links")]
    links: Option<LinksWire>,
}

pub(crate) struct PageIdentity {
    pub(crate) id: String,
    pub(crate) space_id: String,
    pub(crate) title: String,
    pub(crate) parent_id: String,
    pub(crate) version_number: i64,
    pub(crate) web_url: String,
}

impl PageWire {
    pub(crate) fn identity(&self, site_base: &str) -> Option<PageIdentity> {
        let id = self.id.as_deref().filter(|value| valid_id(value))?;
        let space_id = self.space_id.as_deref().filter(|value| valid_id(value))?;
        let title = self
            .title
            .as_deref()
            .filter(|value| !value.is_empty() && value.chars().count() <= 1020)?;
        let version_number = self
            .version
            .as_ref()?
            .number
            .filter(|number| *number >= 1)?;
        let links = self.links.as_ref();
        let base = links
            .and_then(|links| links.base.as_deref())
            .filter(|base| !base.is_empty())
            .unwrap_or(site_base);
        let path = links
            .and_then(|links| links.webui.as_deref())
            .unwrap_or_default();
        Some(PageIdentity {
            id: id.into(),
            space_id: space_id.into(),
            title: title.into(),
            parent_id: self
                .parent_id
                .as_deref()
                .filter(|value| valid_id(value))
                .unwrap_or_default()
                .into(),
            version_number,
            web_url: web_url(base, path),
        })
    }

    pub(crate) fn created_at(&self) -> Option<Rfc3339NanoTimestamp> {
        Rfc3339NanoTimestamp::from_wire(self.created_at.as_deref()?).ok()
    }

    pub(crate) fn version_message(&self) -> &str {
        self.version
            .as_ref()
            .and_then(|version| version.message.as_deref())
            .unwrap_or_default()
    }

    pub(crate) fn storage(&self) -> Option<&str> {
        Some(
            self.body
                .as_ref()?
                .storage
                .as_ref()?
                .value
                .as_deref()
                .unwrap_or(""),
        )
    }
}

pub(crate) fn is_zero(value: &i64) -> bool {
    *value == 0
}

pub(crate) fn validate_title(title: &str) -> Result<(), &'static str> {
    if title.is_empty() {
        return Err("title is required");
    }
    if title.chars().count() > 255 {
        return Err("title cannot exceed 255 characters");
    }
    if title.bytes().any(|byte| byte < b' ' || byte == 127) {
        return Err("title must be one line without control characters");
    }
    Ok(())
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct VersionWire {
    number: Option<i64>,
    created_at: Option<String>,
    author_id: Option<String>,
    minor_edit: Option<bool>,
    message: Option<String>,
}

#[derive(Deserialize)]
struct BodyWire {
    storage: Option<BodyValue>,
    atlas_doc_format: Option<BodyValue>,
}

#[derive(Deserialize)]
struct BodyValue {
    value: Option<String>,
}

#[derive(Deserialize)]
struct LinksWire {
    base: Option<String>,
    webui: Option<String>,
}

fn timestamp(value: Option<String>) -> Rfc3339NanoTimestamp {
    value
        .and_then(|text| Rfc3339NanoTimestamp::from_wire(&text).ok())
        .unwrap_or_default()
}

fn safe_account_id(value: Option<String>) -> String {
    value
        .filter(|id| {
            (1..=128).contains(&id.len())
                && id
                    .bytes()
                    .all(|byte| byte.is_ascii_alphanumeric() || b":_-".contains(&byte))
        })
        .unwrap_or_default()
}
