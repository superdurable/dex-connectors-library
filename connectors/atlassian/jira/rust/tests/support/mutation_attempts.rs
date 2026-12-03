// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::Call;
use serde_json::{Value, json};

pub(super) fn replay<M: dex_connectors_sdk::Mutation>(
    operation: M,
    original: &Call<'_>,
    scenario: &Value,
    counts: impl Fn() -> (usize, usize),
    equal_outputs: impl Fn(&Value, &Value) -> bool,
) where
    M::Input: serde::de::DeserializeOwned,
    M::Output: serde::Serialize,
{
    use dex_connectors_sdk::{OperationOutcome, connectormock::ReplayStepAttempt, run_mutation};
    let name = scenario["name"].as_str().unwrap();
    let input = serde_json::from_value(scenario["input"].clone()).unwrap();
    let call_id = original.id.as_str();
    assert_eq!(
        operation.idempotency_key(&original.id, &input).as_str(),
        scenario["idempotencyKey"].as_str().unwrap(),
        "{name}"
    );
    let restored = scenario.get("priorHeartbeat");
    let mut previous = restored.map(|p| p.get("value").unwrap_or(p).clone());
    let first_attempt_at = std::time::UNIX_EPOCH + std::time::Duration::from_secs(1_792_918_800);
    let first_attempt = restored.and_then(|p| p["attempt"].as_u64()).unwrap_or(0) as u32 + 1;
    let intermediate = scenario
        .get("intermediate")
        .and_then(Value::as_array)
        .map(Vec::as_slice)
        .unwrap_or_default();
    assert_eq!(
        scenario["attempts"].as_u64().unwrap_or(1),
        intermediate.len() as u64 + 1,
        "{name}"
    );
    for (index, expected) in intermediate
        .iter()
        .chain(std::iter::once(&scenario["expected"]))
        .enumerate()
    {
        let step = ReplayStepAttempt::new_with_first_attempt_at(
            name,
            first_attempt + index as u32,
            previous.clone(),
            first_attempt_at,
        )
        .unwrap();
        let call = step
            .new_call(
                original.id.clone(),
                original.connection.clone(),
                original.operation.clone(),
            )
            .unwrap();
        match run_mutation(&operation, &call, &input) {
            OperationOutcome::Retry(error) => {
                assert!(
                    index < intermediate.len() || expected["retry"] == true,
                    "{name}"
                );
                if index == intermediate.len() {
                    assert_eq!(expected["branch"], "", "{name}");
                    assert_eq!(expected["uncertain"], false, "{name}");
                }
                assert_eq!(
                    error.failure().kind.as_wire_str(),
                    expected["failureKind"].as_str().unwrap(),
                    "{name}"
                );
                assert_eq!(
                    error.retry_after_seconds() * 1000.0,
                    expected["retryAfterMs"].as_f64().unwrap(),
                    "{name}"
                );
            }
            OperationOutcome::Completed(result) => {
                assert_eq!(index, intermediate.len(), "{name}");
                assert_eq!(expected["retryAfterMs"], 0, "{name}");
                assert_eq!(expected["retry"], false, "{name}");
                assert_eq!(expected["branch"], result.branch, "{name}");
                assert_eq!(
                    expected["uncertain"],
                    result.branch == "uncertain",
                    "{name}"
                );
                let actual = json!(result.value);
                assert!(
                    equal_outputs(&expected["output"], &actual),
                    "{name}: expected {}, got {actual}",
                    expected["output"]
                );
                assert_eq!(
                    expected["failureKind"],
                    result
                        .failure
                        .map(|f| f.kind.to_string())
                        .unwrap_or_default(),
                    "{name}"
                );
            }
        }
        if let Some(count) = expected.get("exchangeCount") {
            assert_eq!(count.as_u64().unwrap() as usize, counts().0, "{name}");
        }
        apply_heartbeat_mutations(name, &call, &step, expected);
        let actual = step.written_heartbeat();
        let is_cleared = step.is_heartbeat_cleared();
        assert_eq!(
            actual.is_some() || is_cleared,
            expected.get("heartbeat").is_some(),
            "{name}: heartbeat write differs from Go recording"
        );
        assert_eq!(
            is_cleared,
            expected.get("heartbeat") == Some(&json!({"cleared": true})),
            "{name}: heartbeat clear differs from Go recording"
        );
        if is_cleared {
            previous = None;
        }
        if let Some(heartbeat) = actual {
            let recorded = &expected["heartbeat"];
            if recorded.get("singleDispatchMarkers").is_some()
                || heartbeat.get("singleDispatchMarkers").is_none()
            {
                assert_eq!(&heartbeat, recorded, "{name}");
            } else {
                let markers = heartbeat["singleDispatchMarkers"]
                    .as_object()
                    .unwrap_or_else(|| {
                        panic!("{name}: expected a checkpoint map, got {heartbeat}")
                    });
                assert_eq!(markers.len(), 1, "{name}");
                let mut marker = markers
                    .get(call_id)
                    .unwrap_or_else(|| panic!("{name}: checkpoint map lacks {call_id}"))
                    .clone();
                if recorded.get("sendCount").is_none() {
                    let attempt = u64::from(first_attempt) + index as u64;
                    let previous_marker = previous
                        .as_ref()
                        .and_then(|value| match value.get("singleDispatchMarkers") {
                            Some(markers) => markers.get(call_id),
                            None => Some(value),
                        })
                        .filter(|marker| marker["callId"] == call_id);
                    let prior_sends = previous_marker.map_or(attempt - 1, |prior| {
                        let last = prior["attempt"].as_u64().unwrap();
                        let legacy_count = last - u64::from(prior["state"] != "claimed");
                        prior["sendCount"].as_u64().unwrap_or(legacy_count) + (attempt - 1 - last)
                    });
                    let count = prior_sends + u64::from(recorded["state"] == "claimed");
                    assert_eq!(
                        marker.as_object_mut().unwrap().remove("sendCount"),
                        Some(json!(count)),
                        "{name}: possible sends"
                    );
                }
                assert_eq!(&marker, recorded, "{name}");
            }
            // The next attempt resumes from the format persisted by the recorded Go worker.
            previous = Some(recorded.clone());
        }
    }
    let (attempted, sent) = counts();
    assert_eq!(
        attempted,
        scenario["exchanges"].as_array().unwrap().len(),
        "{name}"
    );
    assert_eq!(
        sent as u64,
        scenario["expected"]["requestCount"].as_u64().unwrap(),
        "{name}"
    );
}

/// Corrupts this attempt's heartbeat when the mutation self-test names the scenario.
fn apply_heartbeat_mutations(
    name: &str,
    call: &Call<'_>,
    step: &dex_connectors_sdk::connectormock::ReplayStepAttempt,
    expected: &Value,
) {
    let is_target = |variable: &str| std::env::var(variable).is_ok_and(|value| value == name);
    let has_written = step.written_heartbeat().is_some() || step.is_heartbeat_cleared();
    if is_target("CONNECTOR_CONFORMANCE_MUTATE_HEARTBEAT") && has_written {
        call.record_heartbeat_value(json!({"__wrong_heartbeat_shape__": true}))
            .unwrap();
    }
    if is_target("CONNECTOR_CONFORMANCE_MUTATE_CLEAR_AS_NULL") && step.is_heartbeat_cleared() {
        call.record_heartbeat_value(Value::Null).unwrap();
    }
    if is_target("CONNECTOR_CONFORMANCE_MUTATE_EXTRA_HEARTBEAT")
        && expected.get("heartbeat").is_none()
    {
        call.record_heartbeat_value(json!({"__extra_heartbeat__": true}))
            .unwrap();
    }
}
