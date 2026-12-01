// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpResponse},
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value, json};
use std::{sync::Arc, time::SystemTime};

/// One text part in a Gemini conversation.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct Part {
    /// Nonempty text.
    pub text: String,
}
/// One turn containing one or more text parts.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct Content {
    /// Empty, user, or model.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub role: String,
    /// Ordered text parts.
    pub parts: Vec<Part>,
}
/// Settings and conversation for one billed Gemini request.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GenerateContentRequest {
    /// Optional model ID overriding the connection setting.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub model: String,
    /// System-level instructions, omitted when empty.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub system_instruction: String,
    /// Conversation turns in chronological order.
    pub contents: Vec<Content>,
    /// Optional response MIME type.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub response_mime_type: String,
    /// Optional JSON schema. Implies application/json.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub response_json_schema: Option<Map<String, Value>>,
    /// Sampling temperature from zero to two.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub temperature: Option<f64>,
    /// Maximum generated tokens including thought tokens. Zero uses the provider default.
    #[serde(skip_serializing_if = "is_zero")]
    pub max_output_tokens: i64,
    /// Thinking token budget. Omit for provider default or use -1 for dynamic budgeting.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub thinking_budget: Option<i64>,
}
/// Token counts reported for this request, including cached and thought tokens.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Usage {
    /// Prompt tokens.
    pub prompt_tokens: i64,
    /// Candidate tokens.
    pub candidate_tokens: i64,
    /// Thought tokens.
    pub thoughts_tokens: i64,
    /// Cached subset of prompt tokens.
    pub cached_content_tokens: i64,
    /// Total reported tokens.
    pub total_tokens: i64,
}
/// First candidate's visible text, identity, finish or block reason, and usage.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GenerateContentResponse {
    /// Provider response ID.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub response_id: String,
    /// Model version that generated the response.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub model_version: String,
    /// Concatenated non-thought text on generated or truncated outcomes.
    pub text: String,
    /// First candidate's finish reason.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub finish_reason: String,
    /// Prompt feedback reason when Gemini blocks the request.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub block_reason: String,
    /// Token counts reported by Gemini.
    pub usage: Usage,
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}

pub(crate) fn model_id(value: &str) -> Option<&str> {
    let model = value.strip_prefix("models/").unwrap_or(value);
    ((1..=128).contains(&model.len())
        && model.as_bytes()[0].is_ascii_alphanumeric()
        && model
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'.' | b'-' | b'_')))
    .then_some(model)
}
fn provider_enum(value: &str) -> bool {
    (1..=64).contains(&value.len())
        && value.as_bytes()[0].is_ascii_uppercase()
        && value
            .bytes()
            .all(|b| b.is_ascii_uppercase() || b.is_ascii_digit() || b == b'_')
}
impl GenerateContentRequest {
    fn payload(&self) -> Result<Vec<u8>, &'static str> {
        if self.contents.is_empty()
            || self.contents.iter().any(|c| {
                !matches!(c.role.as_str(), "" | "user" | "model")
                    || c.parts.is_empty()
                    || c.parts.iter().any(|p| p.text.is_empty())
            })
        {
            return Err(
                "Gemini requires at least one valid conversation turn with nonempty text parts",
            );
        }
        let mut payload = json!({"contents":self.contents});
        if !self.system_instruction.is_empty() {
            payload["systemInstruction"] = json!({"parts":[{"text":self.system_instruction}]});
        }
        let mut settings = Map::new();
        if let Some(schema) = &self.response_json_schema {
            if !matches!(self.response_mime_type.as_str(), "" | "application/json") {
                return Err("Response schema requires application/json");
            }
            settings.insert("responseJsonSchema".into(), json!(schema));
            settings.insert("responseMimeType".into(), json!("application/json"));
        } else if !self.response_mime_type.is_empty() {
            settings.insert("responseMimeType".into(), json!(self.response_mime_type));
        }
        if let Some(value) = self.temperature {
            if !(0.0..=2.0).contains(&value) {
                return Err("Temperature must be between zero and two");
            }
            settings.insert("temperature".into(), json!(value));
        }
        if self.max_output_tokens < 0 {
            return Err("Negative maximum output tokens");
        }
        if self.max_output_tokens > 0 {
            settings.insert("maxOutputTokens".into(), json!(self.max_output_tokens));
        }
        if let Some(budget) = self.thinking_budget {
            if budget < -1 {
                return Err("Thinking budget must be at least -1");
            }
            settings.insert("thinkingConfig".into(), json!({"thinkingBudget":budget}));
        }
        if !settings.is_empty() {
            payload["generationConfig"] = Value::Object(settings);
        }
        serde_json::to_vec(&payload).map_err(|_| "Gemini request could not be encoded")
    }
}
/// Generate content through the stateless models.generateContent Query.
pub struct GenerateContentOperation(pub(crate) Arc<Client>);
type Attempt = QueryAttempt<GenerateContentResponse>;
impl Query for GenerateContentOperation {
    type Input = GenerateContentRequest;
    type Output = GenerateContentResponse;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GenerateContent::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> Attempt {
        let defect = |kind, message| {
            QueryAttempt::branch(
                "defect",
                GenerateContentResponse::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let model = if input.model.is_empty() {
            &self.0.model
        } else if let Some(id) = model_id(&input.model) {
            id
        } else {
            return defect(FailureKind::Validation, "Invalid Gemini model ID");
        };
        let body = match input.payload() {
            Ok(body) => body,
            Err(message) => return defect(FailureKind::Validation, message),
        };
        let request =
            match self
                .0
                .provider_request(call, "POST", &format!("/models/{model}:generateContent"))
            {
                Ok(request) => request
                    .header("Content-Type", "application/json")
                    .body(body),
                Err(kind) => return defect(kind, "Gemini credentials unavailable"),
            };
        let Ok(mut response) = self.0.http.send_traced(&request) else {
            return QueryAttempt::retry(
                failure(FailureKind::Transport, "Gemini request failed"),
                0.0,
            );
        };
        let request_id = response
            .headers()
            .get("X-Goog-Request-Id")
            .filter(|v| !v.is_empty())
            .or_else(|| response.headers().get("X-Request-Id"))
            .unwrap_or("");
        let receipt = Receipt {
            call_id: call.id.clone(),
            provider: "gemini".into(),
            provider_request_id: request_id.into(),
            ..Default::default()
        };
        if !(200..300).contains(&response.status()) {
            return status_attempt(response, receipt);
        }
        match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(bytes) => match serde_json::from_slice(&bytes) {
                Ok(wire) => classify(wire, receipt),
                Err(_) => QueryAttempt::branch(
                    "invalidResponse",
                    GenerateContentResponse::default(),
                    receipt,
                    Some(failure(
                        FailureKind::Protocol,
                        "Invalid Gemini response JSON",
                    )),
                ),
            },
            Err(ProviderHttpError::BodyTooLarge(_)) => QueryAttempt::branch(
                "invalidResponse",
                GenerateContentResponse::default(),
                receipt,
                Some(failure(
                    FailureKind::ResponseTooLarge,
                    "Gemini response exceeded configured limit",
                )),
            ),
            Err(_) => QueryAttempt::retry(
                failure(FailureKind::Transport, "Gemini response interrupted"),
                0.0,
            ),
        }
    }
}
fn failure(kind: FailureKind, message: &str) -> Failure {
    Failure::new(kind, "gemini", "generateContent", message)
}
fn status_attempt(mut response: ProviderHttpResponse, receipt: Receipt) -> Attempt {
    let status = response.status();
    let delay = providerhttp::parse_retry_after(
        response.headers().get("Retry-After").unwrap_or(""),
        SystemTime::now(),
    );
    let json = providerhttp::read_bounded_body(&mut response, 65536)
        .ok()
        .and_then(|bytes| serde_json::from_slice::<Value>(&bytes).ok())
        .unwrap_or(Value::Null);
    let envelope = if json.is_array() { &json[0] } else { &json };
    let mut reason = "";
    let mut retry_info = 0.0;
    for detail in envelope["error"]["details"]
        .as_array()
        .into_iter()
        .flatten()
    {
        match detail["@type"].as_str() {
            Some("type.googleapis.com/google.rpc.ErrorInfo") => {
                if let Some(token) = detail["reason"].as_str().filter(|s| provider_enum(s)) {
                    reason = token;
                }
            }
            Some("type.googleapis.com/google.rpc.RetryInfo") => {
                retry_info = detail["retryDelay"]
                    .as_str()
                    .and_then(proto_delay)
                    .unwrap_or(0.0);
            }
            _ => {}
        }
    }
    let retry = matches!(status, 408 | 429) || (status >= 500 && status != 501);
    let kind = match status {
        _ if reason == "API_KEY_INVALID" || status == 401 => FailureKind::Authentication,
        403 => FailureKind::Authorization,
        404 => FailureKind::NotFound,
        409 => FailureKind::Conflict,
        429 => FailureKind::RateLimit,
        _ if retry => FailureKind::Availability,
        _ => FailureKind::ProviderRejection,
    };
    let mut message = format!("Gemini returned HTTP {status}");
    if let Some(code) = envelope["error"]["status"]
        .as_str()
        .filter(|s| provider_enum(s))
    {
        message.push(' ');
        message.push_str(code);
    }
    let problem = failure(kind, &message);
    if retry {
        QueryAttempt::retry(problem, if retry_info > 0.0 { retry_info } else { delay })
    } else {
        QueryAttempt::branch(
            "providerRejected",
            GenerateContentResponse::default(),
            receipt,
            Some(problem),
        )
    }
}
fn proto_delay(value: &str) -> Option<f64> {
    let duration = value.strip_suffix('s')?;
    let (whole, fraction) = duration
        .split_once('.')
        .map_or((duration, None), |(whole, fraction)| {
            (whole, Some(fraction))
        });
    if !(1..=10).contains(&whole.len())
        || !whole.bytes().all(|b| b.is_ascii_digit())
        || fraction
            .is_some_and(|s| !(1..=9).contains(&s.len()) || !s.bytes().all(|b| b.is_ascii_digit()))
    {
        return None;
    }
    duration.parse::<f64>().ok().map(|v| v.min(3600.0))
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct WireResponse {
    response_id: Option<String>,
    model_version: Option<String>,
    candidates: Option<Vec<Candidate>>,
    usage_metadata: Option<WireUsage>,
    prompt_feedback: Option<Feedback>,
}
#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct WireUsage {
    prompt_token_count: Option<i64>,
    candidates_token_count: Option<i64>,
    thoughts_token_count: Option<i64>,
    cached_content_token_count: Option<i64>,
    total_token_count: Option<i64>,
}
#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct Candidate {
    finish_reason: Option<String>,
    content: Option<CandidateContent>,
}
#[derive(Default, Deserialize)]
#[serde(default)]
struct CandidateContent {
    parts: Option<Vec<CandidatePart>>,
}
#[derive(Default, Deserialize)]
#[serde(default)]
struct CandidatePart {
    text: Option<String>,
    thought: Option<bool>,
}
#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct Feedback {
    block_reason: Option<String>,
}
fn classify(wire: WireResponse, mut receipt: Receipt) -> Attempt {
    let usage = wire.usage_metadata.unwrap_or_default();
    let mut value = GenerateContentResponse {
        response_id: wire.response_id.unwrap_or_default(),
        model_version: wire.model_version.unwrap_or_default(),
        usage: Usage {
            prompt_tokens: usage.prompt_token_count.unwrap_or_default(),
            candidate_tokens: usage.candidates_token_count.unwrap_or_default(),
            thoughts_tokens: usage.thoughts_token_count.unwrap_or_default(),
            cached_content_tokens: usage.cached_content_token_count.unwrap_or_default(),
            total_tokens: usage.total_token_count.unwrap_or_default(),
        },
        ..Default::default()
    };
    receipt.provider_object_id = value.response_id.clone();
    let block = wire
        .prompt_feedback
        .and_then(|f| f.block_reason)
        .unwrap_or_default();
    let invalid = || {
        Some(failure(
            FailureKind::Protocol,
            "Gemini returned an unusable candidate",
        ))
    };
    let blocked = || {
        Some(failure(
            FailureKind::ProviderRejection,
            "Gemini blocked this generation",
        ))
    };
    let (branch, problem) = if !block.is_empty() && block != "BLOCK_REASON_UNSPECIFIED" {
        if provider_enum(&block) {
            value.block_reason = block;
            ("blocked", blocked())
        } else {
            ("invalidResponse", invalid())
        }
    } else if let Some(candidate) = wire.candidates.unwrap_or_default().into_iter().next() {
        value.finish_reason = candidate
            .finish_reason
            .filter(|s| provider_enum(s))
            .unwrap_or_default();
        match value.finish_reason.as_str() {
            "STOP" | "MAX_TOKENS" => {
                value.text = candidate
                    .content
                    .and_then(|c| c.parts)
                    .unwrap_or_default()
                    .into_iter()
                    .filter(|p| !p.thought.unwrap_or(false))
                    .filter_map(|p| p.text)
                    .collect();
                if value.finish_reason == "MAX_TOKENS" {
                    (
                        "truncated",
                        Some(failure(
                            FailureKind::ResponseTooLarge,
                            "Gemini reached the output token limit",
                        )),
                    )
                } else if value.text.is_empty() {
                    ("invalidResponse", invalid())
                } else {
                    ("generated", None)
                }
            }
            "SAFETY"
            | "RECITATION"
            | "LANGUAGE"
            | "BLOCKLIST"
            | "PROHIBITED_CONTENT"
            | "SPII"
            | "IMAGE_SAFETY"
            | "IMAGE_PROHIBITED_CONTENT"
            | "IMAGE_RECITATION"
            | "IMAGE_OTHER"
            | "ESCALATION"
            | "PUP_LIMITED_DISABLED" => ("blocked", blocked()),
            _ => ("invalidResponse", invalid()),
        }
    } else {
        ("invalidResponse", invalid())
    };
    QueryAttempt::branch(branch, value, receipt, problem)
}
/// Bind generateContent to the application's connection and typed branch targets.
pub fn new_generate_content_step<I>(
    config: QueryStepConfig<I, GenerateContentOperation>,
) -> Result<QueryStep<I, GenerateContentOperation>, ValidationError> {
    if config.connection.provider != "google" {
        return Err(ValidationError::new("Gemini connection provider differs"));
    }
    QueryStep::new(config)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn request_omits_unset_generation_settings_but_preserves_zero() {
        let mut input = GenerateContentRequest {
            contents: vec![Content {
                role: String::new(),
                parts: vec![Part {
                    text: "Greetings".into(),
                }],
            }],
            ..Default::default()
        };
        let payload: Value = serde_json::from_slice(&input.payload().unwrap()).unwrap();
        assert_eq!(
            payload,
            json!({"contents":[{"parts":[{"text":"Greetings"}]}]})
        );
        input.temperature = Some(0.0);
        input.thinking_budget = Some(0);
        let payload: Value = serde_json::from_slice(&input.payload().unwrap()).unwrap();
        assert_eq!(
            payload["generationConfig"],
            json!({"temperature":0.0,"thinkingConfig":{"thinkingBudget":0}})
        );
        input.temperature = Some(f64::NAN);
        assert!(input.payload().is_err());
        assert_eq!(
            model_id("models/gemini-2.5-flash"),
            Some("gemini-2.5-flash")
        );
        assert_eq!(model_id("models/../other"), None);
    }

    #[test]
    fn policy_and_unknown_finish_reasons_do_not_return_candidate_text() {
        for (reason, expected) in [
            ("SAFETY", "blocked"),
            ("UNKNOWN_REASON", "invalidResponse"),
            ("unsafe value", "invalidResponse"),
        ] {
            let wire=serde_json::from_value(json!({"responseId":"r-1","candidates":[{"finishReason":reason,"content":{"parts":[{"text":"discard me"}]}}]})).unwrap();
            let QueryAttempt::Branch {
                branch,
                value,
                receipt,
                ..
            } = classify(wire, Receipt::default())
            else {
                panic!("expected terminal outcome")
            };
            assert_eq!(branch, expected);
            assert!(value.text.is_empty());
            assert_eq!(receipt.provider_object_id, "r-1");
        }
    }

    #[test]
    fn retry_info_validates_protobuf_duration_and_caps_provider_delay() {
        assert_eq!(proto_delay("0.125s"), Some(0.125));
        assert_eq!(proto_delay("3601s"), Some(3600.0));
        for invalid in ["-1s", "1.s", "1e2s", "1.1234567890s", "0.3"] {
            assert_eq!(proto_delay(invalid), None);
        }
    }
}
