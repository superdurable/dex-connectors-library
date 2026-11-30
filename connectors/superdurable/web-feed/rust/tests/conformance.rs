// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_superdurable_web_feed::*;
use dex_connectors_sdk::providerhttp::{
    ProviderHttpClient, ProviderHttpRequest, read_bounded_body,
};
use std::{
    collections::{HashMap, VecDeque},
    io,
    sync::{Arc, Mutex},
    time::SystemTime,
};
use url::Url;
#[allow(dead_code)]
#[path = "support/http_query_operations.rs"]
mod http_query_operations;

struct RecordedSite {
    origins: Mutex<VecDeque<String>>,
    provider: ProviderHttpClient,
}
impl SiteTransport for RecordedSite {
    fn get(&self, request: &ProviderHttpRequest) -> io::Result<SiteResponse> {
        let mut target = Url::parse(&request.url).unwrap();
        assert_eq!(
            target.origin().ascii_serialization(),
            self.origins
                .lock()
                .unwrap()
                .pop_front()
                .expect("recorded origin")
        );
        // The shared recorder binds one fixed origin and checks the rest of the request.
        target.set_host(Some("recorded.example")).unwrap();
        target.set_port(None).unwrap();
        let mut recorded = ProviderHttpRequest::new(&request.method, target.as_str());
        recorded.headers = request.headers.clone();
        recorded.body = request.body.clone();
        let mut response = self
            .provider
            .send_traced(&recorded)
            .map_err(io::Error::other)?;
        let mut headers = HashMap::new();
        for key in [
            "Location",
            "Content-Type",
            "ETag",
            "Last-Modified",
            "Retry-After",
        ] {
            if let Some(value) = response.headers().get(key) {
                headers.insert(key.to_owned(), value.to_owned());
            }
        }
        Ok(SiteResponse {
            status: response.status(),
            headers,
            body: Box::new(io::Cursor::new(
                read_bounded_body(&mut response, 10485760).map_err(io::Error::other)?,
            )),
        })
    }
}
#[test]
fn replay_go_recordings() {
    http_query_operations::replay("web-feed", "https://recorded.example", |scenario| {
        let mut origins = VecDeque::new();
        if let Some(exchanges) = scenario.document["exchanges"]
            .as_array()
            .filter(|v| !v.is_empty())
        {
            let mut url =
                Url::parse(scenario.document["input"]["url"].as_str().unwrap().trim()).unwrap();
            for exchange in exchanges {
                url.set_scheme("https").unwrap();
                origins.push_back(url.origin().ascii_serialization());
                if let Some(location) = exchange["headers"]["Location"].as_str() {
                    url = url.join(location).unwrap();
                }
            }
        }
        let clock = SystemTime::from(
            chrono::DateTime::parse_from_rfc3339(scenario.document["fixedClock"].as_str().unwrap())
                .unwrap(),
        );
        let client = Arc::new(
            Client::with_transport(
                Config::default(),
                Arc::new(RecordedSite {
                    origins: Mutex::new(origins),
                    provider: scenario.http.clone(),
                }),
                move || clock,
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "readFeed" => scenario.check(client.read_feed()),
            "readPage" => scenario.check(client.read_page()),
            "readPageMetadata" => scenario.check(client.read_page_metadata()),
            "discoverFeeds" => scenario.check(client.discover_feeds()),
            "readSitemap" => scenario.check(client.read_sitemap()),
            _ => panic!("unexpected operation"),
        }
    });
}
