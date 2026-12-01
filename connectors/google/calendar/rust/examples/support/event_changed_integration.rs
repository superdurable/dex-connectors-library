// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use dex_connectors_sdk::{
    dex_sdk::{FlowStatus, SdkError},
    projectconfig::{load_dex_web_project, trigger_inbox::TriggerInboxKey},
};
use ring::digest::{SHA256, digest};
use serde_json::{Value, json};
use std::{
    io::Write,
    time::{Instant, SystemTime, UNIX_EPOCH},
};
use tiny_http::{Response, Server};

const CALENDAR: &str = "team@group.calendar.google.com";

#[test]
fn binding_declares_the_calendar_picker_outputs() {
    let binding = RustGoogleCalendarEventChange::event_changed_binding();
    let [field] = binding.configuration_ui.as_ref().unwrap().units.as_slice() else {
        panic!("one calendar selection unit");
    };
    assert_eq!(field.unit_id, "calendarPicker");
    assert!(!field.required);
    assert!(field.description.contains("https://calendar.google.com"));
    assert!(field.description.contains("primary calendar"));
    assert!(field.description.contains("Restart the Worker"));
    let outputs: Vec<_> = field
        .bindings
        .iter()
        .map(|binding| (binding.port.as_str(), binding.json_pointer.as_str()))
        .collect();
    assert_eq!(
        outputs,
        [
            ("calendarId", "/calendarId"),
            ("calendarName", "/calendarName")
        ]
    );
}

#[test]
#[ignore = "requires a running Dex server"]
fn sync_delivers_changes_and_resumes_the_persisted_cursor() -> Result<(), Box<dyn Error>> {
    let id = SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos();
    let baseline = format!("baseline{id}");
    let created = format!("new{id}");
    let updated = format!("updated{id}");
    let cancelled = format!("cancelled{id}");
    let created_flow_id = flow_id(
        &created,
        "created-etag",
        "2026-03-02T09:00:00Z",
        "confirmed",
    );
    let updated_flow_id = flow_id(
        &updated,
        "updated-etag",
        "2026-03-02T09:00:02Z",
        "confirmed",
    );
    let cancelled_flow_id = flow_id(&cancelled, "", "", "cancelled");
    let baseline_flow_id = flow_id(&baseline, "", "", "confirmed");

    let rows = [
        (
            "maxResults=250",
            200,
            json!({"items":[event(&baseline)],"nextPageToken":"full-page"}),
        ),
        (
            "maxResults=250&pageToken=full-page",
            200,
            json!({"nextSyncToken":"first&token"}),
        ),
        ("maxResults=250&syncToken=first%26token", 429, json!({})),
        (
            "maxResults=250&syncToken=first%26token",
            200,
            json!({"items":[{
            "etag":"created-etag","created":"2026-03-02T09:00:00Z","updated":"2026-03-02T09:00:00Z",
            "id":created,"status":"confirmed","start":{"date":"2026-03-03"},"end":{"date":"2026-03-04"}
        }],"nextPageToken":"incremental-page"}),
        ),
        (
            "maxResults=250&pageToken=incremental-page&syncToken=first%26token",
            200,
            json!({"items":[{
                "id":updated,"status":"confirmed","etag":"updated-etag",
                "created":"2026-03-02T09:00:00Z","updated":"2026-03-02T09:00:02Z",
                "start":{"date":"2026-03-03"},"end":{"date":"2026-03-04"}
            },{"id":cancelled,"status":"cancelled"}],"nextSyncToken":"after-changes"}),
        ),
        ("maxResults=250&syncToken=after-changes", 410, json!({})),
        (
            "maxResults=250",
            200,
            json!({"items":[event(&baseline)],"nextSyncToken":"after-reset"}),
        ),
        (
            "maxResults=250&syncToken=after-reset",
            200,
            json!({"nextSyncToken":"after-restart"}),
        ),
    ];
    let provider = Server::http("127.0.0.1:0").map_err(|error| error.to_string())?;
    let endpoint = format!("http://{}/calendar/v3", provider.server_addr());
    let directory = tempfile::tempdir()?;
    let mut connections = tempfile::NamedTempFile::new_in(directory.path())?;
    connections.write_all(&serde_json::to_vec(&json!({
        "schemaVersion":"connectors.dex.dev/local-connections/v1alpha1",
        "connections":[{
            "connectorId":"google-calendar", "connectionName":CONNECTION_NAME, "provider":"google",
            "authMethodId":"google-oauth",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/google/calendar/go",
            "configuration":{"endpoint":endpoint,"pollInterval":5000000000i64},
            "credentials":{"access_token":"calendar-fixture-token"},
            "credentialExpiresAt":dex_connectors_sdk::Rfc3339NanoTimestamp::from_system_time_utc(SystemTime::now() + Duration::from_secs(3600))
        }],
        "triggerBindings":[{
            "connectorId":"google-calendar", "connectionName":CONNECTION_NAME, "triggerName":"eventChanged",
            "bindingName":BINDING_NAME, "configuration":{"calendarId":CALENDAR,"calendarName":"Team"}
        }]
    }))?)?;

    let provider_thread = std::thread::spawn(move || {
        for (query, status, body) in rows {
            let request = provider
                .recv_timeout(Duration::from_secs(25))
                .unwrap()
                .expect("Calendar fixture request");
            assert_eq!(request.method().as_str(), "GET");
            assert_eq!(
                request.url(),
                format!("/calendar/v3/calendars/{CALENDAR}/events?{query}")
            );
            let authorization = request
                .headers()
                .iter()
                .find(|header| header.field.equiv("Authorization"))
                .unwrap();
            assert_eq!(
                authorization.value.as_str(),
                "Bearer calendar-fixture-token"
            );
            let mut response = Response::from_string(body.to_string()).with_status_code(status);
            if status == 429 {
                response.add_header(tiny_http::Header::from_bytes("Retry-After", "1").unwrap());
            }
            request.respond(response).unwrap();
        }
    });

    let project = load_dex_web_project(connections.path())?;
    let cache_path = tempfile::tempdir()?;
    let observer_cache_path = tempfile::tempdir()?;
    let cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
        observer_cache_path.path(),
        16 << 20,
        1000,
    )?)?);
    let observer = Client::try_new(
        Registry::new().register(RustGoogleCalendarEventChange::default())?,
        cache.clone(),
        ClientOptions::new().server_address(
            std::env::var("DEX_FLOW_SERVICE_ADDRESS").unwrap_or_else(|_| "127.0.0.1:8801".into()),
        ),
    )?;
    let key = TriggerInboxKey::new(
        "google-calendar",
        CONNECTION_NAME,
        "eventChanged",
        BINDING_NAME,
    );
    run_until_checkpoint(&project, cache_path.path(), &key, 4)?;
    let restored = load_dex_web_project(connections.path())?;
    let reset = restored
        .poll_cursor_store(&key)?
        .read_poll_cursor()?
        .state
        .unwrap();
    assert_eq!(
        reset.token,
        format!(r#"{{"calendarId":"{CALENDAR}","syncToken":"after-reset"}}"#)
    );
    assert_eq!(reset.reset_count, 1);
    assert!(reset.last_reset_at_unix_ms.is_some());

    run_until_checkpoint(&restored, cache_path.path(), &key, 5)?;
    provider_thread
        .join()
        .expect("Calendar fixture expectations");
    let final_cursor = restored
        .poll_cursor_store(&key)?
        .read_poll_cursor()?
        .state
        .unwrap();
    assert_eq!(
        final_cursor.token,
        format!(r#"{{"calendarId":"{CALENDAR}","syncToken":"after-restart"}}"#)
    );

    for (flow_id, provider_event_id, kind) in [
        (created_flow_id, created, "created"),
        (updated_flow_id, updated, "updated"),
        (cancelled_flow_id, cancelled, "cancelled"),
    ] {
        let result = observer.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(5))?;
        assert_eq!(result.status(), FlowStatus::Completed);
        let output = result.single_output::<CalendarChangeInput>()?;
        assert_eq!(output.event_id, provider_event_id);
        assert_eq!(output.calendar_id, CALENDAR);
        assert_eq!(output.change_kind, kind);
        assert_eq!(
            format!("google-calendar-event-change-{}", output.trigger_event_id),
            flow_id
        );
    }
    assert!(matches!(
        observer.wait_for_flow_with_timeout(&baseline_flow_id, Duration::from_secs(1)),
        Err(SdkError::FlowNotFound { .. })
    ));
    cache.close()?;
    Ok(())
}

fn run_until_checkpoint(
    project: &LoadedProject,
    cache_path: &Path,
    key: &TriggerInboxKey,
    count: i64,
) -> Result<(), Box<dyn Error>> {
    let worker = CalendarChangeWorker::open(project, cache_path)?;
    let cursor = project.poll_cursor_store(key)?;
    let context = TriggerContext::new();
    std::thread::scope(|scope| -> Result<(), Box<dyn Error>> {
        let running = scope.spawn(|| worker.run(&context));
        let status = (|| -> Result<(), Box<dyn Error>> {
            let deadline = Instant::now() + Duration::from_secs(22);
            loop {
                if cursor
                    .read_poll_cursor()?
                    .state
                    .is_some_and(|state| state.commit_count == count)
                {
                    return Ok(());
                }
                if Instant::now() >= deadline || running.is_finished() {
                    return Err(
                        format!("Google Calendar cursor did not reach commit {count}").into(),
                    );
                }
                std::thread::park_timeout(Duration::from_millis(25));
            }
        })();
        context.cancellation().cancel();
        running
            .join()
            .expect("Calendar Trigger runner")
            .map_err(|error| error as Box<dyn Error>)?;
        status
    })
}

fn event(id: &str) -> Value {
    json!({"id":id,"status":"confirmed","start":{"date":"2026-03-01"},"end":{"date":"2026-03-02"}})
}

fn flow_id(event_id: &str, etag: &str, updated: &str, status: &str) -> String {
    let identity = format!("{CALENDAR}\0{event_id}\0{etag}\0{updated}\0{status}");
    let digest = digest(&SHA256, identity.as_bytes());
    let hex: String = digest.as_ref()[..16]
        .iter()
        .map(|byte| format!("{byte:02x}"))
        .collect();
    format!("google-calendar-event-change-gcal-{hex}")
}
