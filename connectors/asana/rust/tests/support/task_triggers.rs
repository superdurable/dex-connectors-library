// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_asana::{
    ProjectTaskChangedRoute, TaskChangedEvent, new_project_task_trigger_runner,
};
use dex_connectors_sdk::{
    projectconfig::load_dex_web_project,
    trigger::{
        TriggerContext, TriggerError, TriggerEvent, TriggerTarget, is_trigger_delivery_aborted,
    },
};
use serde_json::json;
use std::{
    sync::Arc,
    time::{Duration, Instant},
};
use tiny_http::{Header, Response, Server};

struct NoEvents;
impl TriggerTarget<TaskChangedEvent> for NoEvents {
    fn handle_trigger(
        &self,
        _: &TriggerContext,
        _: &TriggerEvent<TaskChangedEvent>,
    ) -> Result<(), TriggerError> {
        panic!("seed or empty poll delivered an event")
    }
}
struct StopOnDrop<'a>(&'a TriggerContext);
impl Drop for StopOnDrop<'_> {
    fn drop(&mut self) {
        self.0.cancellation().cancel();
    }
}
fn route(name: &str) -> ProjectTaskChangedRoute {
    ProjectTaskChangedRoute {
        binding_name: name.into(),
        target: Arc::new(NoEvents),
    }
}

fn local_project(
    server: &Server,
    bindings: &[(&str, &str)],
) -> (
    tempfile::TempDir,
    dex_connectors_sdk::projectconfig::LoadedProject,
) {
    let dir = tempfile::tempdir().expect("project");
    let path = dir.path().join("connections.json");
    let bindings: Vec<_> = bindings.iter().map(|(binding,project)| json!({
        "connectorId":"asana","connectionName":"main","triggerName":"taskChanged","bindingName":binding,
        "configuration":{"projectId":project}})).collect();
    let listing = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
        "connectorId":"asana","connectionName":"main","provider":"asana","modulePath":"github.com/superdurable/dex-connectors-library/connectors/asana/go",
        "authMethodId":"apiKey","credentials":{"access_token":"fixture-authentication-token"},
        "configuration":{"pollInterval":5_000_000_000i64,"endpoint":format!("http://{}",server.server_addr())}
    }],"triggerBindings":bindings});
    std::fs::write(&path, listing.to_string()).expect("write project");
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        std::fs::set_permissions(&path, std::fs::Permissions::from_mode(0o600))
            .expect("private settings");
    }
    let project = load_dex_web_project(&path).expect("load project");
    (dir, project)
}

#[test]
fn rate_limit_pauses_every_project_on_the_connection_and_cancellation_joins_them() {
    let server = Server::http("127.0.0.1:0").expect("provider");
    let (_directory, project) = local_project(&server, &[("first", "123"), ("second", "456")]);
    assert!(new_project_task_trigger_runner(&project, "main", vec![]).is_err());
    assert!(
        new_project_task_trigger_runner(&project, "main", vec![route("first"), route("first")])
            .is_err()
    );
    let group =
        new_project_task_trigger_runner(&project, "main", vec![route("first"), route("second")])
            .expect("two pollers");
    let context = TriggerContext::new();
    std::thread::scope(|scope| {
        let thread = scope.spawn(|| group.run(&context));
        let stop = StopOnDrop(&context);
        let request = || {
            server
                .recv_timeout(Duration::from_secs(15))
                .expect("listener")
                .expect("poll")
        };
        let project_id = |req: &tiny_http::Request| {
            form_urlencoded::parse(req.url().split_once('?').expect("query").1.as_bytes())
                .find(|(k, _)| k == "resource")
                .expect("resource")
                .1
                .into_owned()
        };
        let first = request();
        let second = request();
        assert_ne!(project_id(&first), project_id(&second));
        first
            .respond(Response::from_string(r#"{"sync":"base","data":[]}"#).with_status_code(412))
            .expect("seed first");
        let limited = Instant::now();
        second
            .respond(
                Response::from_string("")
                    .with_status_code(429)
                    .with_header(Header::from_bytes("Retry-After", "8").expect("retry after")),
            )
            .expect("rate limit second");
        let resumed = request();
        assert!(
            limited.elapsed() >= Duration::from_secs(8),
            "a binding polled before the provider's Retry-After"
        );
        let other = request();
        assert_ne!(project_id(&resumed), project_id(&other));
        drop(stop);
        for request in [resumed, other] {
            request
                .respond(Response::from_string(r#"{"sync":"base","data":[]}"#))
                .expect("complete in-flight HTTP request");
        }
        let aborted = thread
            .join()
            .expect("group joins")
            .expect_err("context canceled");
        assert!(is_trigger_delivery_aborted(aborted.as_ref()));
    });
}

struct RecordedEvents(std::sync::mpsc::Sender<serde_json::Value>);
impl TriggerTarget<TaskChangedEvent> for RecordedEvents {
    fn handle_trigger(
        &self,
        _: &TriggerContext,
        event: &TriggerEvent<TaskChangedEvent>,
    ) -> Result<(), TriggerError> {
        let wire = dex_connectors_sdk::projectconfig::trigger_inbox::encode_trigger_event(event)?;
        self.0.send(serde_json::from_slice(&wire)?)?;
        Ok(())
    }
}

#[test]
fn project_runner_replays_go_event_recordings_and_commits_exact_after_each_page() {
    use dex_connectors_sdk::projectconfig::{
        poll_cursor::PollCursorState, trigger_inbox::TriggerInboxKey,
    };
    let fixture: serde_json::Value =
        serde_json::from_str(include_str!("task-changed.json")).expect("Go recording");
    let server = Server::http("127.0.0.1:0").expect("provider");
    let (_dir, project) = local_project(&server, &[("changes", "1234")]);
    let key = TriggerInboxKey::new("asana", "main", "taskChanged", "changes");
    let cursor = project.poll_cursor_store(&key).expect("cursor");
    for scenario in fixture["cases"].as_array().expect("cases") {
        let seed = scenario["requestedSync"].as_str().expect("token");
        let head = cursor.read_poll_cursor().expect("head");
        cursor
            .replace_poll_cursor(
                &head.revision,
                PollCursorState {
                    token: json!({"projectId":"1234","sync":seed}).to_string(),
                    commit_count: 1,
                    ..Default::default()
                },
            )
            .expect("seed");
        let (events, received) = std::sync::mpsc::channel();
        let runner = dex_connector_asana::new_project_task_changed_trigger(
            &project,
            "main",
            "changes",
            Arc::new(RecordedEvents(events)),
        )
        .expect("runner");
        let context = TriggerContext::new();
        std::thread::scope(|scope| {
            let worker = scope.spawn(|| runner.run(&context));
            let stop = StopOnDrop(&context);
            let request = || {
                server
                    .recv_timeout(Duration::from_secs(10))
                    .expect("HTTP")
                    .expect("poll")
            };
            let req = request();
            let params: std::collections::HashMap<_, _> =
                form_urlencoded::parse(req.url().split_once('?').expect("query").1.as_bytes())
                    .collect();
            assert_eq!(params.get("sync").expect("prior token"), seed);
            req.respond(Response::from_string(
                scenario["providerPage"].as_str().expect("provider page"),
            ))
            .expect("reply");
            let following = request();
            let head = cursor
                .read_poll_cursor()
                .expect("committed")
                .state
                .expect("seeded");
            assert_eq!(
                head.token,
                r#"{"projectId":"1234","sync":"next\u003c\u0026\u003e"}"#
            );
            assert_eq!(
                json!(received.try_iter().collect::<Vec<_>>()),
                scenario["events"],
                "{}",
                scenario["name"]
            );
            assert!(
                project
                    .trigger_inbox(key.clone())
                    .expect("inbox")
                    .pending()
                    .expect("pending")
                    .is_empty()
            );
            drop(stop);
            following
                .respond(Response::from_string(r#"{"sync":"next","data":[]}"#))
                .expect("respond");
            assert!(is_trigger_delivery_aborted(
                worker.join().expect("join").expect_err("stopped").as_ref()
            ));
        });
    }
}
