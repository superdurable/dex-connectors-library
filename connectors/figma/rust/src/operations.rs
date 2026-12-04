// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::FigmaFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use serde_json::value::RawValue;
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};

/// Read a Figma file and its document tree.
pub struct GetFileOperation(pub(crate) Arc<Client>);
impl Query for GetFileOperation {
    type Input = GetFileInput;
    type Output = File;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetFile::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getFile",
            "found",
            file_path(&input.file_key, ""),
            decode_file,
        )
    }
}
/// Bind a getFile Step using its manifest retry policy and branch targets.
pub fn new_get_file_step<I>(
    config: QueryStepConfig<I, GetFileOperation>,
) -> Result<QueryStep<I, GetFileOperation>, ValidationError> {
    if config.connection.provider != "figma" {
        return Err(ValidationError::new("Figma connection provider differs"));
    }
    QueryStep::new(config)
}
/// List comments on a Figma file.
pub struct GetFileCommentsOperation(pub(crate) Arc<Client>);
impl Query for GetFileCommentsOperation {
    type Input = GetFileCommentsInput;
    type Output = FileComments;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetFileComments::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getFileComments",
            "listed",
            file_path(&input.file_key, "/comments"),
            decode_file_comments,
        )
    }
}
/// Bind a getFileComments Step using its manifest retry policy and branch targets.
pub fn new_get_file_comments_step<I>(
    config: QueryStepConfig<I, GetFileCommentsOperation>,
) -> Result<QueryStep<I, GetFileCommentsOperation>, ValidationError> {
    if config.connection.provider != "figma" {
        return Err(ValidationError::new("Figma connection provider differs"));
    }
    QueryStep::new(config)
}
/// Read selected document nodes in a Figma file.
pub struct GetFileNodesOperation(pub(crate) Arc<Client>);
impl Query for GetFileNodesOperation {
    type Input = GetFileNodesInput;
    type Output = FileNodes;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetFileNodes::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        read(
            &self.0,
            call,
            "getFileNodes",
            "found",
            nodes_path(input),
            decode_file_nodes,
        )
    }
}
/// Bind a getFileNodes Step using its manifest retry policy and branch targets.
pub fn new_get_file_nodes_step<I>(
    config: QueryStepConfig<I, GetFileNodesOperation>,
) -> Result<QueryStep<I, GetFileNodesOperation>, ValidationError> {
    if config.connection.provider != "figma" {
        return Err(ValidationError::new("Figma connection provider differs"));
    }
    QueryStep::new(config)
}
fn valid_key(key: &str) -> bool {
    (1..=128).contains(&key.len())
        && key
            .bytes()
            .all(|c| c.is_ascii_alphanumeric() || c == b'_' || c == b'-')
}
fn valid_node_id(id: &str) -> bool {
    let Some((page, node)) = id.split_once(':') else {
        return false;
    };
    [page, node]
        .iter()
        .all(|part| !part.is_empty() && part.bytes().all(|c| c.is_ascii_digit()))
}
fn file_path(key: &str, suffix: &str) -> Result<String, &'static str> {
    valid_key(key)
        .then(|| format!("/files/{key}{suffix}"))
        .ok_or("fileKey is invalid")
}
fn nodes_path(input: &GetFileNodesInput) -> Result<String, &'static str> {
    if !valid_key(&input.file_key) || !(1..=100).contains(&input.node_ids.len()) {
        return Err("fileKey or nodeIds is invalid");
    }
    if !input.node_ids.iter().all(|id| valid_node_id(id)) {
        return Err("nodeIds contains an invalid ID");
    }
    Ok(format!(
        "/files/{}/nodes?ids={}",
        input.file_key,
        input.node_ids.join("%2C").replace(':', "%3A")
    ))
}
fn decode_file(fields: FigmaFields) -> Option<File> {
    let name: String = fields.optional("name").ok()??;
    if name.is_empty() {
        return None;
    }
    Some(File {
        name,
        last_modified: fields.optional("lastmodified").ok()?.unwrap_or_default(),
        document: Some(fields.optional("document").ok()??),
    })
}
fn decode_file_comments(fields: FigmaFields) -> Option<FileComments> {
    let rows: Vec<Option<FigmaFields>> = fields.optional("comments").ok()??;
    let comments = rows
        .into_iter()
        .map(|row| {
            let row = row.unwrap_or_default();
            Some(FileComment {
                id: row.optional("id").ok()?.unwrap_or_default(),
                message: row.optional("message").ok()?.unwrap_or_default(),
            })
        })
        .collect::<Option<_>>()?;
    Some(FileComments { comments })
}
fn decode_file_nodes(fields: FigmaFields) -> Option<FileNodes> {
    let name: String = fields.optional("name").ok()??;
    if name.is_empty() {
        return None;
    }
    let entries: BTreeMap<String, FigmaFields> = fields.optional("nodes").ok()??;
    let nodes = entries
        .into_iter()
        .map(|(id, node)| {
            if !valid_node_id(&id) {
                return None;
            }
            let document: Box<RawValue> = node.optional("document").ok()??;
            Some((id, FileNode { document }))
        })
        .collect::<Option<_>>()?;
    Some(FileNodes {
        name,
        last_modified: fields.optional("lastmodified").ok()?.unwrap_or_default(),
        nodes,
    })
}
fn read<O: Default>(
    client: &Client,
    call: &Call<'_>,
    operation: &str,
    branch: &str,
    path: Result<String, &'static str>,
    decode: fn(FigmaFields) -> Option<O>,
) -> QueryAttempt<O> {
    let fail = |id, kind, message: &str| {
        QueryAttempt::branch(
            id,
            O::default(),
            Receipt::default(),
            Some(Failure::new(kind, "figma", operation, message)),
        )
    };
    let retry = |kind, message, delay| {
        QueryAttempt::retry(Failure::new(kind, "figma", operation, message), delay)
    };
    let path = match path {
        Ok(path) => path,
        Err(message) => return fail("defect", FailureKind::Validation, message),
    };
    let token = match client.resolve_token(call) {
        Ok(key) => key,
        Err(message) => return fail("defect", FailureKind::Authentication, message),
    };
    let mut response = match client.send(&token, &path) {
        Ok(response) => response,
        Err(kind) => return retry(kind, "provider request failed", 0.0),
    };
    let status = response.status();
    match status {
        408 | 409 | 429 | 500.. => {
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return if status == 429 {
                retry(FailureKind::RateLimit, "provider rate limit", delay)
            } else {
                retry(
                    FailureKind::Availability,
                    "provider temporarily unavailable",
                    delay,
                )
            };
        }
        404 => {
            return fail(
                "notFound",
                FailureKind::NotFound,
                "provider resource was not found",
            );
        }
        401 => {
            return fail(
                "providerRejected",
                FailureKind::Authentication,
                "provider rejected the API key",
            );
        }
        403 => {
            return fail(
                "providerRejected",
                FailureKind::Authorization,
                "provider denied the request",
            );
        }
        200 => {}
        _ => {
            return fail(
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("provider rejected HTTP {status}"),
            );
        }
    }
    let body = match providerhttp::read_bounded_body(&mut response, client.max_response_bytes) {
        Ok(body) => body,
        Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
            return fail(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "provider response exceeded configured limit",
            );
        }
        Err(_) => {
            return retry(
                FailureKind::Availability,
                "provider response was interrupted",
                0.0,
            );
        }
    };
    if contains_access_token(&body, token.reveal()) {
        return fail(
            "defect",
            FailureKind::Authentication,
            "provider returned the connection API key",
        );
    }
    match serde_json::from_str(&String::from_utf8_lossy(&body))
        .ok()
        .and_then(decode)
    {
        Some(value) => QueryAttempt::branch(branch, value, Receipt::default(), None),
        None => fail(
            "invalidResponse",
            FailureKind::Protocol,
            "provider returned unusable JSON",
        ),
    }
}
fn contains_access_token(mut body: &[u8], token: &str) -> bool {
    if body
        .windows(token.len())
        .any(|window| window == token.as_bytes())
    {
        return true;
    }
    if !body.contains(&b'\\') {
        return false;
    }
    while let Some(start) = body.iter().position(|&byte| byte == b'"') {
        let mut strings =
            serde_json::Deserializer::from_slice(&body[start..]).into_iter::<String>();
        let Some(Ok(value)) = strings.next() else {
            return false;
        };
        if value.contains(token) {
            return true;
        }
        body = &body[start + strings.byte_offset()..];
    }
    false
}
