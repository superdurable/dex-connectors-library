// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use dex_connectors_sdk::{dex_sdk::FlowStatus, projectconfig::load_dex_web_project};
use serde_json::json;
use std::{
    io::{Read, Write},
    net::TcpStream,
    time::{Instant, SystemTime, UNIX_EPOCH},
};

fn post(address: &str, id: &str, body: &str) -> u16 {
    let mut stream = TcpStream::connect(address).unwrap();
    stream
        .set_read_timeout(Some(Duration::from_secs(5)))
        .unwrap();
    write!(stream,"POST /webhooks/form-submission HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\nContent-Type: application/json\r\nX-ID: {id}\r\nX-Webhook-Token: fixture-only\r\nContent-Length: {}\r\n\r\n{body}",body.len()).unwrap();
    let mut response = String::new();
    stream.read_to_string(&mut response).unwrap();
    response.split_whitespace().nth(1).unwrap().parse().unwrap()
}

#[test]
fn delivers_a_filtered_and_deduplicated_request_to_dex() -> Result<(), Box<dyn Error>> {
    let dir = tempfile::tempdir()?;
    let path = dir.path().join("connections.json");
    let file = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
        "connectorId":"webhook","provider":"webhook","modulePath":"github.com/superdurable/dex-connectors-library/connectors/superdurable/webhook/go","connectionName":CONNECTION_NAME,"authMethodId":"apiKey","credentials":{"signing_secret":"fixture-only"},"configuration":{"verification":"sharedToken","eventIdHeader":"X-ID"}
    }],"triggerBindings":[{"connectorId":"webhook","connectionName":CONNECTION_NAME,"triggerName":"requestReceived","bindingName":BINDING_NAME,"configuration":{"matchPointer":"/type","matchValues":["submitted"]}}]});
    #[cfg(unix)]
    {
        use std::os::unix::fs::OpenOptionsExt;
        std::fs::OpenOptions::new()
            .create_new(true)
            .write(true)
            .mode(0o600)
            .open(&path)?
            .write_all(file.to_string().as_bytes())?;
    }
    #[cfg(not(unix))]
    std::fs::write(&path, file.to_string())?;
    let project = load_dex_web_project(&path)?;
    let app = SubmissionWorker::open(&project, &dir.path().join("cache"))?;
    let ctx = TriggerContext::new();
    let server = tiny_http::Server::http("127.0.0.1:0").map_err(|e| e as Box<dyn Error>)?;
    let address = server.server_addr().to_string();
    let id = format!(
        "test-{}",
        SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
    );
    std::thread::scope(|scope| {
        let runner = scope.spawn(|| app.run(&ctx, &server));
        struct Stop<'a>(&'a TriggerContext);
        impl Drop for Stop<'_> {
            fn drop(&mut self) {
                self.0.cancellation().cancel();
            }
        }
        let stop = Stop(&ctx);
        let deadline = Instant::now() + Duration::from_secs(15);
        loop {
            let status = post(&address, &id, r#"{"type":"ignored"}"#);
            if status == 200 {
                break;
            }
            assert_eq!(status, 503);
            assert!(Instant::now() < deadline);
            std::thread::yield_now();
        }
        for _ in 0..2 {
            assert_eq!(post(&address, &id, r#"{"type":"submitted"}"#), 200);
        }
        let result = app
            .client
            .wait_for_flow_with_timeout(
                &format!("rust-webhook-submission-{id}"),
                Duration::from_secs(15),
            )
            .unwrap();
        assert_eq!(result.status(), FlowStatus::Completed);
        let event: WebhookRequestEvent = result.single_output().unwrap();
        assert_eq!(event.json_body.unwrap().get(), r#"{"type":"submitted"}"#);
        drop(stop);
        runner.join().unwrap().unwrap();
    });
    Ok(())
}
