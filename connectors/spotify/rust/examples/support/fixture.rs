// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_spotify::{Client, project_credentials};
use dex_connectors_sdk::projectconfig::{
    ConnectionKey, ConnectionStore, LoadedProject, load_dex_web_project,
};
use dex_connectors_sdk::providerhttp::*;
use serde_json::{Value, json};
use std::{
    error::Error,
    io::Write,
    sync::{
        Arc,
        atomic::{AtomicUsize, Ordering},
    },
    time::Duration,
};
use tempfile::NamedTempFile;

const CONNECTION: &str = "spotify-playlist-reader";
pub struct SpotifyFixture {
    file: NamedTempFile,
    project: LoadedProject,
    pub scenario: Value,
    api: Arc<SpotifyApi>,
}
impl SpotifyFixture {
    pub fn new(operation: &str) -> Result<Self, Box<dyn Error>> {
        let recordings: Value =
            serde_json::from_str(include_str!("../../tests/support/scenarios.json"))?;
        let cases = recordings["scenarios"].as_array().unwrap();
        let scenario = cases
            .iter()
            .find(|s| match operation {
                "searchArtists" => s["name"] == "searchArtistsLargeTotal",
                "listPlaylistTracks" => s["name"] == "playlistTrackPageExactCounts",
                _ => {
                    s["operation"] == operation
                        && matches!(s["expected"]["branch"].as_str(), Some("found" | "listed"))
                }
            })
            .unwrap()
            .clone();
        let mut file = NamedTempFile::new()?;
        let document = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"spotify","connectionName":CONNECTION,"modulePath":"github.com/superdurable/dex-connectors-library/connectors/spotify/go","provider":"spotify","configuration":{"timeout":"14.5s500ms"},"credentialExpiresAt":"2099-01-01T00:00:00Z","credentials":{"oauth_client_id":"test-id","oauth_client_secret":"test-secret","access_token":"existing","refresh_token":"test-refresh"}
        }]});
        file.write_all(&serde_json::to_vec(&document)?)?;
        let project = load_dex_web_project(file.path())?;
        let api = Arc::new(SpotifyApi {
            exchange: scenario["exchanges"][0].clone(),
            renew: operation == "getArtist",
            retry: operation == "searchArtists",
            store: project.connections().clone(),
            reads: 0.into(),
            exchanges: 0.into(),
        });
        Ok(Self {
            file,
            project,
            scenario,
            api,
        })
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        Client::from_project(&self.project, CONNECTION)?;
        let credentials = Arc::new(project_credentials(&self.project, CONNECTION)?);
        let http = ProviderHttpClient::with_transport(self.api.clone(), Duration::from_secs(15))?;
        Ok(Arc::new(Client::with_http_client(
            "https://api.spotify.com/v1",
            4 << 20,
            credentials,
            http,
        )?))
    }
    pub fn verify(&self) -> Result<(), Box<dyn Error>> {
        assert_eq!(
            self.api.reads.load(Ordering::SeqCst),
            1 + usize::from(self.api.renew || self.api.retry)
        );
        assert_eq!(
            self.api.exchanges.load(Ordering::SeqCst),
            usize::from(self.api.renew)
        );
        if self.api.renew {
            let project: Value = serde_json::from_slice(&std::fs::read(self.file.path())?)?;
            let stored = &project["connections"][0]["credentials"];
            assert_eq!(stored["access_token"], "replacement");
            assert_eq!(stored["refresh_token"], "replacement-refresh");
        }
        Ok(())
    }
}
struct SpotifyApi {
    exchange: Value,
    renew: bool,
    retry: bool,
    store: ConnectionStore,
    reads: AtomicUsize,
    exchanges: AtomicUsize,
}
impl ProviderHttpTransport for SpotifyApi {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        timeout: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        assert_eq!(timeout, Duration::from_secs(15));
        let (status, body) = if request.url == "https://accounts.spotify.com/api/token" {
            assert!(self.renew);
            assert_eq!(request.method, "POST");
            assert!(
                std::str::from_utf8(&request.body)
                    .unwrap()
                    .contains("refresh_token=test-refresh")
            );
            self.exchanges.fetch_add(1, Ordering::SeqCst);
            (200,json!({"access_token":"replacement","refresh_token":"replacement-refresh","expires_in":3600,"scope":"playlist-read-private","token_type":"Bearer"}).to_string())
        } else {
            let read = self.reads.fetch_add(1, Ordering::SeqCst);
            let token = if self.renew && read > 0 {
                "Bearer replacement"
            } else {
                "Bearer existing"
            };
            assert!(
                request
                    .headers
                    .iter()
                    .any(|(k, v)| k.eq_ignore_ascii_case("Authorization") && v == token)
            );
            assert_eq!(request.method, "GET");
            assert_eq!(
                url::Url::parse(&request.url).unwrap().path(),
                self.exchange["path"]
            );
            if self.renew && read == 0 {
                let key = ConnectionKey::new("spotify", CONNECTION);
                let (mut material, prior) = self.store.read_credential_material(&key).unwrap();
                material.expires_at = Some(
                    dex_connectors_sdk::Rfc3339NanoTimestamp::from_wire("2000-01-01T00:00:00Z")
                        .unwrap(),
                );
                self.store
                    .replace_credential(&key, prior.revision, &material)
                    .unwrap();
                (401, String::new())
            } else if self.retry && read == 0 {
                (503, String::new())
            } else {
                (200, self.exchange["body"].as_str().unwrap().to_owned())
            }
        };
        Ok(ProviderHttpResponse::new(
            status,
            ResponseHeaders::new(vec![]),
            Box::new(std::io::Cursor::new(body.into_bytes())),
        ))
    }
}
