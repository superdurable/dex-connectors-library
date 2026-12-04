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

fn reply(server: &Server, sync: Option<&str>, status: u16, body: Value) {
    let req = server
        .recv_timeout(Duration::from_secs(20))
        .expect("receive")
        .expect("Asana poll");
    let params: std::collections::HashMap<_, _> =
        form_urlencoded::parse(req.url().split_once('?').expect("query").1.as_bytes()).collect();
    assert_eq!(params.get("sync").map(|s| s.as_ref()), sync);
    req.respond(Response::from_string(body.to_string()).with_status_code(status))
        .expect("respond");
}
fn committed(project: &LoadedProject, key: &TriggerInboxKey, sync: &str) -> PollCursorState {
    let deadline = Instant::now() + Duration::from_secs(10);
    let cursor = project.poll_cursor_store(key).expect("cursor");
    loop {
        if let Some(state) = cursor.read_poll_cursor().expect("head").state
            && serde_json::from_str::<Value>(&state.token).expect("Asana position")["sync"] == sync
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
fn reopens_the_project_reseeds_an_expired_cursor_and_starts_the_flow() -> Result<(), Box<dyn Error>>
{
    let server = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
    let directory = tempfile::tempdir()?;
    let path = directory.path().join("connections.json");
    let file = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
        "connectorId":"asana","provider":"asana","modulePath":"github.com/superdurable/dex-connectors-library/connectors/asana/go",
        "connectionName":CONNECTION_NAME,"authMethodId":"apiKey","credentials":{"access_token":"fixture-token-private"},
        "configuration":{"endpoint":format!("http://{}",server.server_addr()),"pollInterval":5_000_000_000i64}
    }],"triggerBindings":[{"connectorId":"asana","connectionName":CONNECTION_NAME,"triggerName":"taskChanged","bindingName":BINDING_NAME,
        "configuration":{"workspaceId":"10","projectId":"1234","projectName":"Engineering"}}]});
    std::fs::write(&path, file.to_string())?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        std::fs::set_permissions(&path, std::fs::Permissions::from_mode(0o600))?;
    }
    let key = TriggerInboxKey::new("asana", CONNECTION_NAME, "taskChanged", BINDING_NAME);
    {
        let first = load_dex_web_project(&path)?;
        let app = TaskChangeWorker::open(&first, &directory.path().join("first-cache"))?;
        let context = TriggerContext::new();
        std::thread::scope(|scope| {
            let handle = scope.spawn(|| app.run(&context));
            let stop = CancelOnDrop(&context);
            reply(&server, None, 412, json!({"sync":"expired"}));
            assert_eq!(committed(&first, &key, "expired").commit_count, 1);
            drop(stop);
            handle.join().expect("worker joins").expect("worker stops");
        });
    }
    let restored = load_dex_web_project(&path)?;
    let app = TaskChangeWorker::open(&restored, &directory.path().join("next-cache"))?;
    let context = TriggerContext::new();
    let token = format!(
        "seed-{}",
        SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
    );
    std::thread::scope(|scope| {
        let handle = scope.spawn(|| app.run(&context));
        let stop = CancelOnDrop(&context);
        reply(&server, Some("expired"), 412, json!({"sync":"replace"}));
        reply(&server, None, 200, json!({"sync":token,"data":[]}));
        reply(
            &server,
            Some(&token),
            200,
            json!({"sync":"next","has_more":true,"data":[{"resource":{"gid":"42","resource_type":"task","name":"Review"},"action":"added","created_at":"2026-01-01T00:00:00Z"}]}),
        );
        reply(&server, Some("next"), 200, json!({"sync":"next","data":[]}));
        let state = committed(&restored, &key, "next");
        assert_eq!((state.reset_count, state.commit_count), (1, 3));
        assert!(state.last_reset_at_unix_ms.is_some());
        let identity = [
            token.as_str(),
            "1234",
            "42",
            "added",
            "2026-01-01T00:00:00Z",
            "",
            "",
        ]
        .join("\0");
        let digest = Sha256::digest(identity.as_bytes());
        let id = format!(
            "asana-task-change-asana-{:032x}",
            u128::from_be_bytes(digest[..16].try_into().expect("prefix"))
        );
        let result = app
            .client
            .wait_for_flow_with_timeout(&id, Duration::from_secs(15))
            .expect("Flow");
        assert_eq!(result.status(), FlowStatus::Completed);
        let change: TaskChangedEvent = result.single_output().expect("result");
        assert_eq!(change.task.id, "42");
        assert_eq!(change.task.name, "Review");
        assert!(
            restored
                .trigger_inbox(key.clone())
                .expect("inbox")
                .pending()
                .expect("pending")
                .is_empty()
        );
        drop(stop);
        handle.join().expect("worker joins").expect("worker stops");
    });
    Ok(())
}
