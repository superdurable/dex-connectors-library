// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Checks connector-owned heartbeat values through a replayed Step attempt.

use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, OperationRef, connectormock::ReplayStepAttempt,
};
use serde_json::json;

#[test]
fn reads_the_previous_checkpoint_and_exposes_writes_to_replay() {
    let identity = CallId::new("2a14ed65-5477-5f24-b778-9cf731b07902");
    let connection = ConnectionRef::new("example", "example");
    let operation = OperationRef::new("example", "write");
    let prior = json!({"callId": identity.as_str(), "attempt": 1, "state": "notSent"});
    let step = ReplayStepAttempt::new("retry-checkpoint", 2, Some(prior.clone())).unwrap();
    let call = step
        .new_call(identity.clone(), connection.clone(), operation.clone())
        .unwrap();
    assert_eq!(call.last_heartbeat_value().unwrap(), Some(prior.clone()));
    let next =
        json!({"callId": identity.as_str(), "attempt": 2, "source": "queued", "target": "running"});
    call.record_heartbeat_value(next.clone()).unwrap();
    assert_eq!(step.written_heartbeat(), Some(next));
    assert_eq!(call.last_heartbeat_value().unwrap(), Some(prior));

    for previous in [None, Some(json!(null))] {
        let step = ReplayStepAttempt::new("retry-checkpoint", 2, previous.clone()).unwrap();
        let call = step
            .new_call(identity.clone(), connection.clone(), operation.clone())
            .unwrap();
        assert_eq!(call.last_heartbeat_value().unwrap(), previous);
    }

    let standalone = Call::new(identity, connection, operation).unwrap();
    assert!(standalone.last_heartbeat_value().is_err());
    assert!(standalone.record_heartbeat_value(json!(null)).is_err());
}
