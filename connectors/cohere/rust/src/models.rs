// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

fn is_zero(value: &i64) -> bool {
    *value == 0
}

/// ChatMessage is one text message in chronological order.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ChatMessage {
    /// Role is system, user, or assistant.
    pub role: String,
    /// Content is the nonempty message text.
    pub content: String,
}

/// ChatInput selects a model and a text conversation for one generation.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ChatInput {
    /// Model is a Cohere Chat model ID.
    pub model: String,
    /// Messages are chronological text messages.
    pub messages: Vec<ChatMessage>,
    /// MaxTokens limits generated output tokens; zero uses the model default.
    #[serde(skip_serializing_if = "is_zero")]
    pub max_tokens: i64,
}

/// ChatOutput contains the provider reply and completion reason.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ChatOutput {
    /// ID is the provider response identifier.
    pub id: String,
    /// Text is the concatenated text content.
    pub text: String,
    /// FinishReason identifies why generation stopped.
    #[serde(rename = "finishReason")]
    pub finish_reason: String,
}

/// EmbedInput asks Cohere to embed up to 96 texts as float vectors.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct EmbedInput {
    /// Model is a Cohere Embed model ID.
    pub model: String,
    /// Texts are text inputs; the response has one vector per text.
    pub texts: Vec<String>,
    /// InputType is search_document, search_query, classification, or clustering.
    pub input_type: String,
}

/// EmbedOutput contains float embeddings in input order.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct EmbedOutput {
    /// ID is Cohere's embedding response ID.
    pub id: String,
    /// Embeddings contains one float vector per text.
    pub embeddings: Vec<Vec<f64>>,
}

/// RerankInput asks Cohere to rank documents for a text query.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct RerankInput {
    /// Model is a Cohere Rerank model ID.
    pub model: String,
    /// Query is the relevance question.
    pub query: String,
    /// Documents are text passages to rank, in original order.
    pub documents: Vec<String>,
    /// TopN limits returned results; zero returns all.
    #[serde(skip_serializing_if = "is_zero")]
    pub top_n: i64,
}

/// RankedDocument identifies one input document and its relevance score.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct RankedDocument {
    /// Index is the document's zero-based position in the input.
    pub index: i64,
    /// RelevanceScore is Cohere's score for that document.
    #[serde(rename = "relevanceScore")]
    pub relevance_score: f64,
}

/// RerankOutput contains document indices sorted by relevance.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct RerankOutput {
    /// Results are the ranked document indices and scores.
    pub results: Vec<RankedDocument>,
}
