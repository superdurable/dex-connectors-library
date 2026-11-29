// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::CohereFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use serde_json::{Value, json};
use std::{collections::HashSet, sync::Arc, time::SystemTime};

/// Generate one reply to a text conversation.
pub struct ChatOperation(pub(crate) Arc<Client>);
impl Query for ChatOperation {
    type Input = ChatInput;
    type Output = ChatOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::Chat::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        query(
            &self.0,
            call,
            "chat",
            "answered",
            chat_payload(input),
            chat_output,
        )
    }
}
/// Bind the chat Step to the named Cohere connection and its branch targets.
pub fn new_chat_step<I>(
    config: QueryStepConfig<I, ChatOperation>,
) -> Result<QueryStep<I, ChatOperation>, ValidationError> {
    if config.connection.provider != "cohere" {
        return Err(ValidationError::new("Cohere connection provider differs"));
    }
    QueryStep::new(config)
}

/// Embed a batch of texts as ordered vectors.
pub struct EmbedOperation(pub(crate) Arc<Client>);
impl Query for EmbedOperation {
    type Input = EmbedInput;
    type Output = EmbedOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::Embed::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        query(
            &self.0,
            call,
            "embed",
            "embedded",
            embed_payload(input),
            |root| embed_output(root, input),
        )
    }
}
/// Bind the embed Step to the named Cohere connection and its branch targets.
pub fn new_embed_step<I>(
    config: QueryStepConfig<I, EmbedOperation>,
) -> Result<QueryStep<I, EmbedOperation>, ValidationError> {
    if config.connection.provider != "cohere" {
        return Err(ValidationError::new("Cohere connection provider differs"));
    }
    QueryStep::new(config)
}

/// Rank input documents by relevance to a query.
pub struct RerankOperation(pub(crate) Arc<Client>);
impl Query for RerankOperation {
    type Input = RerankInput;
    type Output = RerankOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::Rerank::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        query(
            &self.0,
            call,
            "rerank",
            "ranked",
            rerank_payload(input),
            |root| rerank_output(root, input),
        )
    }
}
/// Bind the rerank Step to the named Cohere connection and its branch targets.
pub fn new_rerank_step<I>(
    config: QueryStepConfig<I, RerankOperation>,
) -> Result<QueryStep<I, RerankOperation>, ValidationError> {
    if config.connection.provider != "cohere" {
        return Err(ValidationError::new("Cohere connection provider differs"));
    }
    QueryStep::new(config)
}
fn query<O: Default>(
    client: &Client,
    call: &Call<'_>,
    operation: &str,
    branch: &str,
    payload: Option<Value>,
    decode: impl FnOnce(&CohereFields) -> Option<O>,
) -> QueryAttempt<O> {
    let failed = |target, kind, message| {
        QueryAttempt::branch(
            target,
            O::default(),
            Receipt::default(),
            Some(Failure::new(kind, "cohere", operation, message)),
        )
    };
    let retry = |kind, delay| {
        QueryAttempt::retry(
            Failure::new(kind, "cohere", operation, "Cohere temporarily unavailable"),
            delay,
        )
    };
    let Some(payload) = payload else {
        return failed("defect", FailureKind::Validation, "invalid query input");
    };
    let token = match client.resolve_token(call) {
        Ok(token) => token,
        Err(message) => return failed("defect", FailureKind::Authentication, message),
    };
    let mut response = match client.send(
        &token,
        &format!("/v2/{operation}"),
        payload.to_string().into_bytes(),
    ) {
        Ok(response) => response,
        Err(kind) => return retry(kind, 0.0),
    };
    let status = response.status();
    if status != 200 {
        let failure = match status {
            408 | 409 | 429 | 500.. => {
                let delay = providerhttp::parse_retry_after(
                    response.headers().get("Retry-After").unwrap_or(""),
                    SystemTime::now(),
                );
                return retry(
                    if status == 429 {
                        FailureKind::RateLimit
                    } else {
                        FailureKind::Availability
                    },
                    delay,
                );
            }
            401 | 498 => FailureKind::Authentication,
            403 => FailureKind::Authorization,
            _ => FailureKind::ProviderRejection,
        };
        return failed("providerRejected", failure, "Cohere rejected the request");
    }
    let bytes = match providerhttp::read_bounded_body(&mut response, client.max_response_bytes) {
        Ok(bytes) => bytes,
        Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
            return failed(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "response exceeds the configured limit",
            );
        }
        Err(_) => return retry(FailureKind::Availability, 0.0),
    };
    match serde_json::from_str::<CohereFields>(&String::from_utf8_lossy(&bytes))
        .ok()
        .and_then(|root| decode(&root))
    {
        Some(output) => QueryAttempt::branch(branch, output, Receipt::default(), None),
        None => failed(
            "invalidResponse",
            FailureKind::Protocol,
            "Cohere returned unusable JSON",
        ),
    }
}

fn chat_payload(input: &ChatInput) -> Option<Value> {
    if input.model.trim().is_empty()
        || input.messages.is_empty()
        || input.messages.len() > 100
        || input.max_tokens < 0
        || input.messages.iter().any(|message| {
            message.content.trim().is_empty()
                || !matches!(message.role.as_str(), "user" | "assistant" | "system")
        })
    {
        return None;
    }
    Some(json!(input))
}

fn chat_output(root: &CohereFields) -> Option<ChatOutput> {
    let id = text(root, "id")?;
    let finish_reason = text(root, "finish_reason")?;
    let message = root.optional::<CohereFields>("message").ok()??;
    if id.is_empty() || finish_reason.is_empty() || text(&message, "role")? != "assistant" {
        return None;
    }
    let parts = message.optional::<Vec<CohereFields>>("content").ok()??;
    let mut content = String::new();
    for part in parts {
        if text(&part, "type")? != "text" {
            return None;
        }
        content.push_str(&text(&part, "text")?);
    }
    (!content.is_empty()).then_some(ChatOutput {
        id,
        text: content,
        finish_reason,
    })
}

fn embed_payload(input: &EmbedInput) -> Option<Value> {
    if input.model.trim().is_empty()
        || input.texts.is_empty()
        || input.texts.len() > 96
        || input.texts.iter().any(|text| text.trim().is_empty())
        || !matches!(
            input.input_type.as_str(),
            "search_document" | "search_query" | "classification" | "clustering"
        )
    {
        return None;
    }
    Some(
        json!({"model":input.model,"texts":input.texts,"input_type":input.input_type,"embedding_types":["float"]}),
    )
}

fn embed_output(root: &CohereFields, input: &EmbedInput) -> Option<EmbedOutput> {
    let id = text(root, "id")?;
    let fields = root.optional::<CohereFields>("embeddings").ok()??;
    let vectors = fields.optional::<Vec<Vec<Option<f64>>>>("float").ok()??;
    if id.is_empty() || vectors.len() != input.texts.len() || vectors.iter().any(Vec::is_empty) {
        return None;
    }
    Some(EmbedOutput {
        id,
        embeddings: vectors
            .into_iter()
            .map(|vector| vector.into_iter().map(Option::unwrap_or_default).collect())
            .collect(),
    })
}

fn rerank_payload(input: &RerankInput) -> Option<Value> {
    if input.model.trim().is_empty()
        || input.query.trim().is_empty()
        || input.documents.is_empty()
        || input.documents.len() > 1000
        || input.documents.iter().any(|doc| doc.trim().is_empty())
        || input.top_n < 0
        || input.top_n as usize > input.documents.len()
    {
        return None;
    }
    Some(json!(input))
}

fn rerank_output(root: &CohereFields, input: &RerankInput) -> Option<RerankOutput> {
    let rows = root
        .optional::<Vec<Option<CohereFields>>>("results")
        .ok()??;
    let mut seen = HashSet::new();
    let mut results = Vec::with_capacity(rows.len());
    for row in rows {
        let row = row.unwrap_or_default();
        let index = row.optional::<i64>("index").ok()?.unwrap_or_default();
        let relevance_score = row
            .optional::<f64>("relevance_score")
            .ok()?
            .unwrap_or_default();
        if index < 0 || index as usize >= input.documents.len() || !seen.insert(index) {
            return None;
        }
        results.push(RankedDocument {
            index,
            relevance_score,
        });
    }
    Some(RerankOutput { results })
}

fn text(row: &CohereFields, name: &str) -> Option<String> {
    Some(row.optional::<String>(name).ok()?.unwrap_or_default())
}
