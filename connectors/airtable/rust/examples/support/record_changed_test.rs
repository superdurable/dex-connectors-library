// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use dex_connectors_sdk::{
    dex_sdk::FlowStatus,
    projectconfig::{
        load_dex_web_project, poll_cursor::PollCursorState, trigger_inbox::TriggerInboxKey,
    },
};
use serde_json::{Value, json};

use std::time::{Instant, SystemTime, UNIX_EPOCH};
use tiny_http::{Response, Server};

fn reply(server: &Server, sort: Option<&str>, offset: &str, status: u16, body: Value) {
    let mut req = server
        .recv_timeout(Duration::from_secs(20))
        .unwrap()
        .expect("Airtable poll");
    assert!(
        req.headers().iter().any(|h| h.field.equiv("Authorization")
            && h.value.as_str() == "Bearer fixture-token-private")
    );
    if let Some(direction) = sort {
        assert_eq!(req.method().as_str(), "POST");
        assert_eq!(
            req.url(),
            "/v0/appRefundBase0001/tblPolicies000001/listRecords"
        );
        let payload: Value = serde_json::from_reader(req.as_reader()).unwrap();
        assert_eq!(payload["pageSize"], 100);
        assert_eq!(
            payload["sort"][0],
            json!({"field":"fldModified000001","direction":direction})
        );
        assert_eq!(payload["offset"].as_str().unwrap_or(""), offset);
        assert!(
            payload["filterByFormula"]
                .as_str()
                .unwrap()
                .starts_with("IS_AFTER({fldModified000001}, DATETIME_PARSE(")
        );
    } else {
        assert_eq!(req.method().as_str(), "GET");
        assert_eq!(req.url(), "/v0/meta/bases/appRefundBase0001/tables");
    }
    req.respond(Response::from_string(body.to_string()).with_status_code(status))
        .unwrap();
}
fn schema(server: &Server, field: &str) {
    reply(
        server,
        None,
        "",
        200,
        json!({"tables":[{"id":"tblPolicies000001","fields":[{"id":"fldModified000001","name":field,"type":"lastModifiedTime","options":{"result":{"type":"dateTime"}}}]}]}),
    );
}
fn committed(project: &LoadedProject, key: &TriggerInboxKey, sync: &str) -> PollCursorState {
    let deadline = Instant::now() + Duration::from_secs(10);
    let cursor = project.poll_cursor_store(key).expect("cursor");
    loop {
        if let Some(state) = cursor.read_poll_cursor().expect("head").state
            && serde_json::from_str::<Value>(&state.token).expect("Airtable position")["after"]
                == sync
        {
            return state;
        }
        assert!(
            Instant::now() < deadline,
            "timed out waiting for committed page"
        );
        std::thread::park_timeout(Duration::from_millis(15));
    }
}

struct CancelOnDrop<'a>(&'a TriggerContext);
impl Drop for CancelOnDrop<'_> {
    fn drop(&mut self) {
        self.0.cancellation().cancel();
    }
}

#[test]
fn resumes_the_project_cursor_restarts_an_expired_scan_and_delivers_a_flow()
-> Result<(), Box<dyn Error>> {
    let server = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
    let directory = tempfile::tempdir()?;
    let path = directory.path().join("connections.json");
    let file = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
        "connectorId":"airtable","provider":"airtable","modulePath":"github.com/superdurable/dex-connectors-library/connectors/airtable/go",
        "connectionName":CONNECTION_NAME,"authMethodId":"apiKey","credentials":{"personal_access_token":"fixture-token-private"},
        "configuration":{"endpoint":format!("http://{}",server.server_addr()),"pollInterval":1_000_000_000i64}
    }],"triggerBindings":[{"connectorId":"airtable","connectionName":CONNECTION_NAME,"triggerName":"recordChanged","bindingName":BINDING_NAME,
        "configuration":{"baseId":"appRefundBase0001","tableId":"tblPolicies000001","fieldId":"fldModified000001"}}]});
    std::fs::write(&path, file.to_string())?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        std::fs::set_permissions(&path, std::fs::Permissions::from_mode(0o600))?;
    }
    let key = TriggerInboxKey::new("airtable", CONNECTION_NAME, "recordChanged", BINDING_NAME);
    {
        let first = load_dex_web_project(&path)?;
        let app = RecordChangeWorker::open(&first, &directory.path().join("first-cache"))?;
        let context = TriggerContext::new();
        std::thread::scope(|scope| {
            let handle = scope.spawn(|| app.run(&context));
            let stop = CancelOnDrop(&context);
            schema(&server, "Before rename");
            reply(&server, Some("desc"), "", 200, json!({"records":[]}));
            assert_eq!(committed(&first, &key, "").commit_count, 1);
            drop(stop);
            handle.join().expect("worker joins").expect("worker stops");
        });
    }
    let restored = load_dex_web_project(&path)?;
    let app = RecordChangeWorker::open(&restored, &directory.path().join("next-cache"))?;
    let context = TriggerContext::new();
    let record_id = format!(
        "rec{:014}",
        SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos() % 100_000_000_000_000
    );
    let at = "2026-10-01T12:13:14.123456789Z";
    std::thread::scope(|scope| {
        let handle = scope.spawn(|| app.run(&context));
        let stop = CancelOnDrop(&context);
        schema(&server, "After rename");
        let row = json!({"id":record_id,"createdTime":at,"fields":{"After rename":at}});
        reply(
            &server,
            Some("asc"),
            "",
            200,
            json!({"records":[row],"offset":"next"}),
        );
        reply(
            &server,
            Some("asc"),
            "next",
            422,
            json!({"error":{"type":"LIST_RECORDS_ITERATOR_NOT_AVAILABLE"}}),
        );
        reply(&server, Some("asc"), "", 200, json!({"records":[row]}));
        let state = committed(&restored, &key, at);
        assert_eq!(state.reset_count, 0);
        let id = format!("airtable-record-change-{record_id}-20261001T121314123456789Z");
        let result = app
            .client
            .wait_for_flow_with_timeout(&id, Duration::from_secs(15))
            .expect("Flow");
        assert_eq!(result.status(), FlowStatus::Completed);
        let change: RecordChangedEvent = result.single_output().expect("result");
        assert_eq!(change.record.id, record_id);
        assert!(change.is_created_record);
        assert_eq!(change.last_modified_time.as_wire_str(), at);
        assert!(
            restored
                .trigger_inbox(key.clone())
                .expect("inbox")
                .pending()
                .expect("pending")
                .is_empty()
        );
        let later = "2026-10-01T12:13:16Z";
        let renamed = json!({"id":record_id,"createdTime":at,"fields":{"Changed at":later}});
        reply(&server, Some("asc"), "", 200, json!({"records":[renamed]}));
        schema(&server, "Changed at");
        reply(&server, Some("asc"), "", 200, json!({"records":[renamed]}));
        reply(&server, Some("asc"), "", 200, json!({"records":[renamed]}));
        let updated = app
            .client
            .wait_for_flow_with_timeout(
                &format!("airtable-record-change-{record_id}-20261001T121316000000000Z"),
                Duration::from_secs(15),
            )
            .expect("edited record Flow");
        assert_eq!(updated.status(), FlowStatus::Completed);
        let payload: RecordChangedEvent = updated.single_output().expect("edited record");
        assert!(!payload.is_created_record);
        assert_eq!(payload.last_modified_time.as_wire_str(), later);
        drop(stop);
        handle.join().expect("worker joins").expect("worker stops");
    });
    Ok(())
}

#[test]
fn exposes_three_required_picker_units_with_stable_outputs() {
    let binding = RustAirtableRecordChange::record_changed_binding();
    assert_eq!(binding.definition.trigger.trigger_name, "recordChanged");
    let units = binding.configuration_ui.unwrap().units;
    let expected = [
        ("basePicker", vec!["baseId", "baseName"]),
        ("tablePicker", vec!["baseId", "tableId", "tableName"]),
        (
            "lastModifiedTimeFieldPicker",
            vec!["baseId", "tableId", "fieldId", "fieldName"],
        ),
    ];
    assert_eq!(units.len(), expected.len());
    for (unit, (name, ports)) in units.iter().zip(expected) {
        assert!(unit.required);
        assert_eq!(unit.unit_id, name);
        assert!(unit.description.contains("It cannot be blank."));
        assert_eq!(unit.bindings.len(), ports.len());
        for (binding, port) in unit.bindings.iter().zip(ports) {
            assert_eq!(binding.port, port);
            assert_eq!(binding.json_pointer, format!("/{port}"));
        }
    }
}
