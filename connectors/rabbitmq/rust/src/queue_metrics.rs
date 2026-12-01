// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, fields::Fields, generated_definitions, path_segment, valid_identity};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError},
};
use serde::{Deserialize, Serialize};
use std::{sync::Arc, time::SystemTime};

/// Exact identity of a queue in a RabbitMQ virtual host.
#[derive(Debug, Default, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct GetQueueMetricsInput {
    /// RabbitMQ virtual host containing the queue.
    pub virtual_host: String,
    /// Queue name in that virtual host.
    pub name: String,
}
/// Current queue statistics returned by the Management API.
#[derive(Debug, Default, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct QueueMetrics {
    /// Virtual host containing this queue.
    pub virtual_host: String,
    /// Queue name within the virtual host.
    pub name: String,
    /// Total messages reported by the queue.
    pub messages: i64,
    /// Current number of consumers.
    pub consumers: i64,
    /// RabbitMQ queue state.
    pub state: String,
}
/// Read one queue and retry when RabbitMQ has not yet collected statistics.
pub struct GetQueueMetricsOperation(pub(crate) Arc<Client>);
impl Query for GetQueueMetricsOperation {
    type Input = GetQueueMetricsInput;
    type Output = QueueMetrics;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetQueueMetrics::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "rabbitmq", "getQueueMetrics", message);
        let branch = |name, kind, message| {
            QueryAttempt::branch(
                name,
                QueueMetrics::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, message, delay| QueryAttempt::retry(failure(kind, message), delay);
        if !valid_identity(&input.virtual_host) || !valid_identity(&input.name) {
            return branch(
                "defect",
                FailureKind::Validation,
                "Invalid RabbitMQ queue identity",
            );
        }
        let path = format!(
            "/api/queues/{}/{}",
            path_segment(&input.virtual_host),
            path_segment(&input.name)
        );
        let Ok(request) = self.0.request(call, "GET", &path) else {
            return branch(
                "defect",
                FailureKind::Authentication,
                "RabbitMQ credentials are unavailable",
            );
        };
        let Ok(mut response) = self.0.http.send_traced(&request) else {
            return retry(FailureKind::Transport, "RabbitMQ request failed", 0.0);
        };
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match response.status() {
            429 => {
                return retry(
                    FailureKind::RateLimit,
                    "RabbitMQ rate limited the request",
                    delay,
                );
            }
            408 | 500.. => {
                return retry(
                    FailureKind::Availability,
                    "RabbitMQ is temporarily unavailable",
                    delay,
                );
            }
            404 => {
                return branch(
                    "notFound",
                    FailureKind::ProviderRejection,
                    "RabbitMQ queue or virtual host was not found",
                );
            }
            200 => {}
            _ => {
                return branch(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "RabbitMQ rejected the queue request",
                );
            }
        }
        let bytes = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes)
        {
            Ok(bytes) => bytes,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return branch(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "RabbitMQ response exceeded the limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Transport,
                    "RabbitMQ response was interrupted",
                    0.0,
                );
            }
        };
        match decode(&bytes, input) {
            Some(Some(metrics)) => QueryAttempt::branch("found", metrics, Receipt::default(), None),
            Some(None) => retry(
                FailureKind::Availability,
                "RabbitMQ has not collected queue statistics yet",
                0.0,
            ),
            None => branch(
                "invalidResponse",
                FailureKind::Protocol,
                "RabbitMQ returned invalid queue metrics",
            ),
        }
    }
}
fn decode(bytes: &[u8], input: &GetQueueMetricsInput) -> Option<Option<QueueMetrics>> {
    let fields: Fields = serde_json::from_str(&String::from_utf8_lossy(bytes)).ok()?;
    let mut metrics = QueueMetrics::default();
    let (mut messages, mut consumers, mut state) = (None, None, None);
    for (name, raw) in fields.0 {
        match name.to_ascii_lowercase().as_str() {
            "vhost" if raw.get() != "null" => {
                metrics.virtual_host = serde_json::from_str(raw.get()).ok()?
            }
            "name" if raw.get() != "null" => metrics.name = serde_json::from_str(raw.get()).ok()?,
            "messages" => messages = serde_json::from_str(raw.get()).ok()?,
            "consumers" => consumers = serde_json::from_str(raw.get()).ok()?,
            "state" => state = serde_json::from_str(raw.get()).ok()?,
            _ => {}
        }
    }
    if metrics.virtual_host != input.virtual_host || metrics.name != input.name {
        return None;
    }
    let (Some(messages), Some(consumers), Some(state)) = (messages, consumers, state) else {
        return Some(None);
    };
    metrics.messages = messages;
    metrics.consumers = consumers;
    metrics.state = state;
    (messages >= 0 && consumers >= 0 && !metrics.state.is_empty()).then_some(Some(metrics))
}
/// Construct a queue metrics Step with the supplied branch targets.
pub fn new_get_queue_metrics_step<I>(
    config: QueryStepConfig<I, GetQueueMetricsOperation>,
) -> Result<QueryStep<I, GetQueueMetricsOperation>, ValidationError> {
    if config.connection.provider != "rabbitmq" {
        return Err(ValidationError::new("RabbitMQ provider differs"));
    }
    QueryStep::new(config)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn counters_require_exact_identity_and_signed_integers() {
        let input = GetQueueMetricsInput {
            virtual_host: "/".into(),
            name: "work".into(),
        };
        let decode_counters = |fields: &str| {
            decode(
                format!(r#"{{"vhost":"/","name":"work",{fields}}}"#).as_bytes(),
                &input,
            )
        };
        let full =
            decode_counters(r#""messages":9223372036854775807,"consumers":0,"state":"running""#)
                .unwrap()
                .unwrap();
        assert_eq!(full.messages, i64::MAX);
        for fields in [
            r#""messages":1.0,"consumers":0,"state":"running""#,
            r#""messages":9223372036854775808,"consumers":0,"state":"running""#,
            r#""messages":"bad","MESSAGES":0,"consumers":0,"state":"running""#,
            r#""messages":-1,"consumers":0,"state":"running""#,
            r#""name":"other","consumers":null"#,
        ] {
            assert!(decode_counters(fields).is_none(), "{fields}");
        }
        assert!(
            decode_counters(r#""messages":1,"consumers":null,"state":"running""#)
                .unwrap()
                .is_none()
        );
    }
}
