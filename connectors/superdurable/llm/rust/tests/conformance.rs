// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use dex_connector_superdurable_llm::GenerateTextQuery;
use dex_connector_superdurable_llm::connection::GenerationConnection;
use dex_connectors_sdk::connectormock::ReplayStepAttempt;
use dex_connectors_sdk::textgen::{TextGenerationRequest, TextGenerationResponse};
use dex_connectors_sdk::{
    Call, Query, QueryAttempt, QueryDefinition, SecretString, StaticCredentialProvider,
};
use serde_json::{Value, json};

#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

const KEY: &str = "sk-llm-conformance-key";
const OPENAI_SCENARIOS: [&str; 9] = [
    "generated",
    "truncated",
    "blocked",
    "provider-rejected",
    "invalid-response",
    "defect-all-fields",
    "retry-429",
    "retry-503",
    "transport-before-send",
];

// Select the connection and its request origin by scenario name, as the Go adapter does.
fn scenario_connection(name: &str) -> (Value, &'static str) {
    if name.starts_with("anthropic-compatible-") {
        let origin = "https://gateway.example/anthropic";
        let configuration = json!({
            "provider": "anthropic-compatible", "baseUrl": origin, "model": "gateway-model",
        });
        return (configuration, origin);
    }
    if name.starts_with("openai-compatible-responses-") {
        let origin = "https://gateway.example/v1";
        let configuration = json!({
            "provider": "openai-compatible", "baseUrl": origin, "model": "gateway-model",
            "openaiCompatibleApi": "responses",
        });
        return (configuration, origin);
    }
    assert!(
        OPENAI_SCENARIOS.contains(&name),
        "{name} has no known llm connection"
    );
    (
        json!({"provider": "openai", "model": "gpt-6-sol"}),
        "https://api.openai.com/v1",
    )
}

// GenerateTextQuery requires a Step attempt, which the shared runner's Call lacks.
struct ReplayedStepQuery(GenerateTextQuery);

impl Query for ReplayedStepQuery {
    type Input = TextGenerationRequest;
    type Output = TextGenerationResponse;

    fn definition(&self) -> QueryDefinition {
        self.0.definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let step = ReplayStepAttempt::new("llm-conformance-flow", 1, None).unwrap();
        let step_call = step
            .new_call(
                call.id.clone(),
                call.connection.clone(),
                call.operation.clone(),
            )
            .unwrap();
        self.0.invoke(&step_call, input)
    }
}

#[test]
fn replays_go_recorded_scenarios() {
    // Named and gateway connections share request paths, so the origin follows the scenario.
    let scenario_origin = Arc::new(Mutex::new(""));
    let request_origin = scenario_origin.clone();
    http_query_operations::replay_at_origins(
        "llm",
        move |_| *request_origin.lock().unwrap(),
        http_query_operations::check_request_content,
        |scenario| {
            assert_eq!(scenario.operation_id, "generateText", "{}", scenario.name);
            let (configuration, origin) = scenario_connection(scenario.name);
            *scenario_origin.lock().unwrap() = origin;
            let credentials = StaticCredentialProvider::new(HashMap::from([(
                scenario.connection.clone(),
                SecretString::new(KEY),
            )]));
            let connection = GenerationConnection::from_configuration_with_http_client(
                configuration,
                scenario.http.clone(),
            )
            .unwrap();
            scenario.check(ReplayedStepQuery(GenerateTextQuery::new(
                connection,
                Arc::new(credentials),
            )));
        },
    );
}
