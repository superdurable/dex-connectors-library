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

fn reply(server: &Server, status: u16, body: Value) {
    let req = server
        .recv_timeout(Duration::from_secs(20))
        .expect("receive")
        .expect("LinkedIn poll");
    assert_eq!(req.url(), "/userinfo");
    assert!(
        req.headers().iter().any(|h| h.field.equiv("Authorization")
            && h.value.as_str() == "Bearer fixture-token-private")
    );
    req.respond(Response::from_string(body.to_string()).with_status_code(status))
        .expect("respond");
}
fn committed(project: &LoadedProject, key: &TriggerInboxKey, count: i64) -> PollCursorState {
    let deadline = Instant::now() + Duration::from_secs(10);
    let cursor = project.poll_cursor_store(key).expect("cursor");
    loop {
        if let Some(state) = cursor.read_poll_cursor().expect("head").state
            && state.commit_count == count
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
fn resumes_the_committed_profile_and_starts_the_flow() -> Result<(), Box<dyn Error>> {
    let server = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
    let directory = tempfile::tempdir()?;
    let path = directory.path().join("connections.json");
    let file = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
        "connectorId":"linkedin","provider":"linkedin","modulePath":"github.com/superdurable/dex-connectors-library/connectors/linkedin/go",
        "connectionName":CONNECTION_NAME,"authMethodId":"oauth2","credentials":{"access_token":"fixture-token-private"},
        "configuration":{"userInfoUrl":format!("http://{}/userinfo",server.server_addr()),"pollInterval":60_000_000_000i64}
    }],"triggerBindings":[{"connectorId":"linkedin","connectionName":CONNECTION_NAME,"triggerName":"profileChanged","bindingName":BINDING_NAME,
        "configuration":{}}]});
    std::fs::write(&path, file.to_string())?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        std::fs::set_permissions(&path, std::fs::Permissions::from_mode(0o600))?;
    }
    let key = TriggerInboxKey::new("linkedin", CONNECTION_NAME, "profileChanged", BINDING_NAME);
    let subject = format!(
        "member-{}",
        SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
    );
    let before = json!({"sub":subject,"name":"Ada"});
    let after = json!({"sub":subject,"name":"Ada King"});
    let hash = |name: &str| -> String {
        let tracked = format!(
            r#"{{"name":"{name}","givenName":"","familyName":"","email":"","emailVerified":false,"picture":"","locale":""}}"#
        );
        format!("{:x}", Sha256::digest(tracked))[..32].to_owned()
    };
    let identity = [subject.clone(), hash("Ada"), hash("Ada King"), "0".into()].join("\0");
    let id = format!(
        "linkedin-profile-change-linkedin-profile-{}",
        &format!("{:x}", Sha256::digest(identity))[..32]
    );
    {
        let first = load_dex_web_project(&path)?;
        let app = ProfileChangeWorker::open(&first, &directory.path().join("first-cache"))?;
        let context = TriggerContext::new();
        std::thread::scope(|scope| {
            let handle = scope.spawn(|| app.run(&context));
            let stop = CancelOnDrop(&context);
            reply(&server, 200, before);
            assert_eq!(committed(&first, &key, 1).commit_count, 1);
            drop(stop);
            handle.join().expect("worker joins").expect("worker stops");
        });
    }
    let restored = load_dex_web_project(&path)?;
    let app = ProfileChangeWorker::open(&restored, &directory.path().join("next-cache"))?;
    let context = TriggerContext::new();
    std::thread::scope(|scope| {
        let handle = scope.spawn(|| app.run(&context));
        let stop = CancelOnDrop(&context);
        reply(&server, 200, after);
        let state = committed(&restored, &key, 2);
        assert_eq!(state.reset_count, 0);
        let inbox = restored.trigger_inbox(key.clone()).expect("inbox");
        let deadline = Instant::now() + Duration::from_secs(15);
        while !inbox.pending().expect("pending").is_empty() {
            assert!(Instant::now() < deadline, "waiting for durable delivery");
            std::thread::park_timeout(Duration::from_millis(10));
        }
        let result = app
            .client
            .wait_for_flow_with_timeout(&id, Duration::from_secs(15))
            .expect("Flow");
        assert_eq!(result.status(), FlowStatus::Completed);
        let change: ProfileChangedEvent = result.single_output().expect("result");
        assert_eq!(change.subject, subject);
        assert_eq!(change.previous.name, "Ada");
        assert_eq!(change.current.name, "Ada King");
        assert_eq!(change.changed_fields, vec!["name"]);
        drop(stop);
        handle.join().expect("worker joins").expect("worker stops");
    });
    Ok(())
}
