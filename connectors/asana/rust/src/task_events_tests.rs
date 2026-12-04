// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use crate::Config;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use serde_json::json;
use tiny_http::{Header, Response, Server};

const TOKEN: &str = "private-fixture-token";
fn from_response(
    status: u16,
    body: &str,
    sync: Option<&str>,
    bound: usize,
) -> Result<TaskEventPage, FetchError> {
    let server = Server::http("127.0.0.1:0").expect("HTTP listener");
    let address = server.server_addr().to_string();
    let connection = ConnectionRef::new("asana", "main");
    let credentials = StaticCredentialProvider::new(HashMap::from([(
        connection.clone(),
        SecretString::new(TOKEN),
    )]));
    let client = Client::new(
        Config {
            endpoint: format!("http://{address}"),
            max_response_bytes: bound,
        },
        Arc::new(credentials),
    )
    .expect("fixture client");
    let fetcher = TaskEventFetcher {
        client: Arc::new(client),
        connection,
        project_id: "1234".into(),
    };
    std::thread::scope(|scope| {
        scope.spawn(|| {
            let request = server
                .recv_timeout(Duration::from_secs(5))
                .expect("receive")
                .expect("Asana request");
            assert_eq!(request.method().as_str(), "GET");
            assert_eq!(
                request
                    .headers()
                    .iter()
                    .find(|h| h.field.equiv("Authorization"))
                    .expect("bearer")
                    .value
                    .as_str(),
                format!("Bearer {TOKEN}")
            );
            let (path, query) = request.url().split_once('?').expect("query");
            assert_eq!(path, "/events");
            let query: HashMap<_, _> = form_urlencoded::parse(query.as_bytes()).collect();
            assert_eq!(query.get("resource").expect("project"), "1234");
            assert_eq!(query.get("opt_fields").expect("fields"), EVENT_FIELDS);
            assert_eq!(query.get("sync").map(|s| s.as_ref()), sync);
            request
                .respond(
                    Response::from_string(body)
                        .with_status_code(status)
                        .with_header(Header::from_bytes("Retry-After", "47").expect("header")),
                )
                .expect("respond");
        });
        let token = sync.map(|sync| json!({"projectId":"1234","sync":sync}).to_string());
        fetcher.fetch(token.as_deref())
    })
}

#[test]
fn seeds_without_backlog_and_classifies_expiry_quota_corruption_and_bounds() {
    let body = r#"{"sync":"s","has_more":true,"data":[{"action":"deleted","resource":{"gid":"11","resource_type":"task"}}]}"#;
    for status in [200, 412] {
        let seeded = from_response(status, body, None, 4096).expect("seed");
        assert!(seeded.events.is_empty() && !seeded.more);
    }
    assert!(matches!(
        from_response(412, body, Some("old"), 4096),
        Err(FetchError::InvalidCursor)
    ));
    assert!(
        matches!(from_response(429,"",Some("old"),4096),Err(FetchError::RateLimited(d)) if d==Duration::from_secs(47))
    );
    for (status, body, bound) in [
        (412, "{}", 4096),
        (200, "{}", 4096),
        (200, "bad json", 4096),
        (500, "", 4096),
        (200, body, 4),
        (200, r#"{"sync":"private\u002dfixture-token"}"#, 4096),
        (
            200,
            r#"{"sync":"ok","data":[{"action":"moved","resource":{"gid":"2","resource_type":"task"}}]}"#,
            4096,
        ),
    ] {
        assert!(matches!(
            from_response(status, body, Some("old"), bound),
            Err(FetchError::Failed)
        ));
    }
    let large = json!({"sync":"s","data":vec![json!(null);101]}).to_string();
    assert!(matches!(
        from_response(200, &large, Some("old"), 4096),
        Err(FetchError::Failed)
    ));
}

#[test]
fn rejects_foreign_or_corrupt_positions_before_resolving_a_credential() {
    let client = Client::new(
        Default::default(),
        Arc::new(StaticCredentialProvider::new(HashMap::new())),
    )
    .expect("client");
    let fetcher = TaskEventFetcher {
        client: Arc::new(client),
        connection: ConnectionRef::new("asana", "main"),
        project_id: "1234".into(),
    };
    for cursor in [
        "",
        "null",
        "{}",
        r#"{"projectId":"other","sync":"s"}"#,
        r#"{"projectId":"1234","sync":""}"#,
    ] {
        assert!(matches!(
            fetcher.fetch(Some(cursor)),
            Err(FetchError::InvalidCursor)
        ));
    }
    for (status, sync) in [(200, None), (200, Some("old")), (412, Some("old"))] {
        assert!(matches!(
            from_response(
                status,
                r#"{"sync":"new","data":[{"resource":{"resource_type":"story","gid":5}}]}"#,
                sync,
                4096
            ),
            Err(FetchError::Failed)
        ));
    }
}
