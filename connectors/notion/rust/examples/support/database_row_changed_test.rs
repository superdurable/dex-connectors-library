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
use sha2::{Digest, Sha256};
use std::time::{Instant, SystemTime, UNIX_EPOCH};
use tiny_http::{Response, Server};

const SOURCE: &str = "2a4d6f80-1b3c-4d5e-8f70-112233445566";

fn respond(server: &Server, expected: Value, status: u16, body: Value) {
    let mut request = server
        .recv_timeout(Duration::from_secs(12))
        .unwrap()
        .expect("Notion poll");
    assert_eq!(request.method().as_str(), "POST");
    assert_eq!(request.url(), format!("/v1/data_sources/{SOURCE}/query"));
    assert!(request.headers().iter().any(|header| {
        header.field.equiv("Authorization")
            && header.value.as_str() == "Bearer ntn_test_row_trigger"
    }));
    let payload: Value = serde_json::from_reader(request.as_reader()).unwrap();
    assert_eq!(payload, expected);
    request
        .respond(Response::from_string(body.to_string()).with_status_code(status))
        .unwrap();
}

fn query(after: &str, cursor: &str) -> Value {
    let mut payload = json!({
        "page_size": if after.is_empty() { 1 } else { 2 },
        "result_type": "page",
        "sorts": [{"timestamp":"last_edited_time","direction": if after.is_empty() { "descending" } else { "ascending" }}],
    });
    if !after.is_empty() {
        payload["filter"] =
            json!({"timestamp":"last_edited_time","last_edited_time":{"on_or_after":after}});
    }
    if !cursor.is_empty() {
        payload["start_cursor"] = json!(cursor);
    }
    payload
}

fn row(id: &str, at: &str) -> Value {
    json!({
        "object":"page", "id": id, "created_time":at,"last_edited_time":at,
        "parent":{"type":"data_source_id","data_source_id":SOURCE},
        "properties":{"Name":{"type":"title","title":[{"plain_text":"Notion change"}]}}
    })
}

fn committed(project: &LoadedProject, key: &TriggerInboxKey, count: i64) -> PollCursorState {
    let deadline = Instant::now() + Duration::from_secs(10);
    let cursor = project.poll_cursor_store(key).unwrap();
    loop {
        if let Some(state) = cursor.read_poll_cursor().unwrap().state
            && state.commit_count >= count
        {
            return state;
        }
        assert!(Instant::now() < deadline, "poll cursor did not commit");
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
#[ignore = "requires a running Dex server"]
fn resumes_a_saved_cursor_and_delivers_each_row_once_after_a_stale_page()
-> Result<(), Box<dyn Error>> {
    let server = Server::http("127.0.0.1:0").map_err(|error| error.to_string())?;
    let directory = tempfile::tempdir()?;
    let path = directory.path().join("connections.json");
    let file = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
        "connectorId":"notion","provider":"notion","modulePath":"github.com/superdurable/dex-connectors-library/connectors/notion/go",
        "connectionName":CONNECTION_NAME,"authMethodId":"apiKey","credentials":{"api_token":"ntn_test_row_trigger"},
        "configuration":{"endpoint":format!("http://{}",server.server_addr()),"pollInterval":5_000_000_000i64,"pollPageSize":2}
    }],"triggerBindings":[{"connectorId":"notion","connectionName":CONNECTION_NAME,"triggerName":"databaseRowChanged","bindingName":BINDING_NAME,
        "configuration":{"dataSourceId":SOURCE,"dataSourceName":"Fixture"}}]});
    std::fs::write(&path, file.to_string())?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        std::fs::set_permissions(&path, std::fs::Permissions::from_mode(0o600))?;
    }
    let key = TriggerInboxKey::new(
        "notion",
        CONNECTION_NAME,
        "databaseRowChanged",
        BINDING_NAME,
    );
    let first = load_dex_web_project(&path)?;
    let baseline = RowChangeWorker::open(&first, &directory.path().join("first-cache"))?;
    let context = TriggerContext::new();
    std::thread::scope(|scope| {
        let worker = scope.spawn(|| baseline.run(&context));
        let stop = CancelOnDrop(&context);
        respond(&server, query("", ""), 200, json!({"results":[]}));
        respond(
            &server,
            query("1970-01-01T00:00:00Z", ""),
            200,
            json!({"results":[]}),
        );
        let state = committed(&first, &key, 1);
        let cursor: Value = serde_json::from_str(&state.token).unwrap();
        assert_eq!(cursor["highWater"], "1970-01-01T00:02:00Z");
        drop(stop);
        worker.join().unwrap().unwrap();
    });

    let restored = load_dex_web_project(&path)?;
    let app = RowChangeWorker::open(&restored, &directory.path().join("next-cache"))?;
    let context = TriggerContext::new();
    let suffix = SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos() & 0xffffffffff;
    let first_id = format!("1f3c9a2e-5b7d-4e8a-9c01-01{suffix:010x}");
    let second_id = format!("1f3c9a2e-5b7d-4e8a-9c01-02{suffix:010x}");
    let at = "2026-11-02T09:11:00.123456789Z";
    std::thread::scope(|scope| {
        let worker = scope.spawn(|| app.run(&context));
        let stop = CancelOnDrop(&context);
        let first = row(&first_id, at);
        let second = row(&second_id, at);
        respond(
            &server,
            query("1970-01-01T00:00:00Z", ""),
            200,
            json!({"results":[first],"has_more":true,"next_cursor":"rows-1"}),
        );
        respond(
            &server,
            query("1970-01-01T00:00:00Z", "rows-1"),
            400,
            json!({"code":"validation_error"}),
        );
        respond(
            &server,
            query("2026-11-02T09:09:00.123456789Z", ""),
            200,
            json!({"results":[first, second],"has_more":false}),
        );
        let state = committed(&restored, &key, 4);
        assert_eq!(state.reset_count, 0);
        let cursor: Value = serde_json::from_str(&state.token).unwrap();
        assert_eq!(cursor["highWater"], at);
        assert_eq!(cursor["startCursor"], Value::Null);
        assert_eq!(cursor["seen"][0]["rows"].as_array().unwrap().len(), 2);
        for row_id in [&first_id, &second_id] {
            let digest = Sha256::digest([SOURCE, row_id, at].join("\0"));
            let event_id: String = digest[..16]
                .iter()
                .map(|byte| format!("{byte:02x}"))
                .collect();
            let result = app
                .client
                .wait_for_flow_with_timeout(
                    &format!("rust-notion-row-change-notion-row-{event_id}"),
                    Duration::from_secs(15),
                )
                .expect("delivered Notion row Flow");
            assert_eq!(result.status(), FlowStatus::Completed);
            let payload: RowChangeInput = result.single_output().unwrap();
            assert_eq!(payload.row_id, *row_id);
            assert_eq!(payload.change_kind, "created");
            assert_eq!(payload.data_source_id, SOURCE);
        }
        let deadline = Instant::now() + Duration::from_secs(10);
        let inbox = restored.trigger_inbox(key.clone()).unwrap();
        while !inbox.pending().unwrap().is_empty() {
            assert!(Instant::now() < deadline, "delivery was not acknowledged");
            std::thread::park_timeout(Duration::from_millis(15));
        }
        drop(stop);
        worker.join().unwrap().unwrap();
    });
    Ok(())
}

#[test]
fn declares_the_required_picker_and_its_saved_outputs() {
    let binding = RustNotionDatabaseRowChange::row_changed_binding();
    assert_eq!(
        binding.definition.trigger.trigger_name,
        "databaseRowChanged"
    );
    let units = binding.configuration_ui.unwrap().units;
    assert_eq!(units.len(), 1);
    let unit = &units[0];
    assert!(unit.required);
    assert_eq!(unit.unit_id, "dataSourcePicker");
    assert!(unit.description.contains("https://app.notion.com"));
    for (binding, port) in unit.bindings.iter().zip(["dataSourceId", "dataSourceName"]) {
        assert_eq!(binding.port, port);
        assert_eq!(binding.json_pointer, format!("/{port}"));
    }
    assert_eq!(unit.bindings.len(), 2);
}
