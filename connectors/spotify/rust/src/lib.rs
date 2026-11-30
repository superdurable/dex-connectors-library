// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Spotify catalog and playlist Queries for Dex Flows.
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod catalog;
mod models;
mod provider_fields;
mod request_paths;
pub use credentials::{Credentials, project_credentials};
pub use models::*;

use dex_connectors_sdk as sdk;
use sdk::oauthtoken::ManifestCredentialRefreshDriver;
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, ValidationError,
};
use std::sync::Arc;
use std::time::Duration;

/// Endpoint, per-request timeout and maximum body size used by the catalog and playlist Queries.
pub struct Config {
    /// Spotify Web API endpoint. Blank selects the public Spotify API.
    pub endpoint: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes read from each response, including provider errors. Defaults to 4 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            endpoint: "https://api.spotify.com/v1".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 4 << 20,
        }
    }
}
/// A validated Spotify API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and coordinated token renewal.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("spotify", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Spotify connection is missing")?;
        if entry.provider != "spotify" {
            return Err("Spotify project connection provider differs".into());
        }
        let mut config = Config::default();
        let settings = entry.configuration.to_json_object()?;
        for (name, value) in settings {
            match name.as_str() {
                "endpoint" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "endpoint" => {
                    config.endpoint = value
                        .as_str()
                        .ok_or("invalid Spotify API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = match value.as_str() {
                        Some(text) => {
                            parse_timeout(text).ok_or("invalid Spotify timeout setting")?
                        }
                        None => Duration::from_nanos(
                            value
                                .as_i64()
                                .and_then(|n| u64::try_from(n).ok())
                                .ok_or("invalid Spotify timeout setting")?,
                        ),
                    }
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Spotify response size setting")?
                }
                _ => return Err("unknown Spotify setting".into()),
            }
        }
        Ok(Self::new(
            config,
            Arc::new(project_credentials(project, connection_name)?),
        )?)
    }
    /// Construct a client with a redirect-safe transport and renewable credentials.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let mut config = config;
        let defaults = Config::default();
        if config.endpoint.is_empty() {
            config.endpoint = defaults.endpoint
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes
        }
        let policy = if config
            .endpoint
            .get(..7)
            .is_some_and(|scheme| scheme.eq_ignore_ascii_case("http://"))
        {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(
            &config.endpoint,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for both token exchanges and bounded Spotify reads.
    pub fn with_http_client(
        endpoint: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(endpoint)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Spotify response size limit must be positive",
            ));
        }
        let declaration: serde_json::Value =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Spotify authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Spotify",
            &declaration,
            http.clone(),
            Default::default(),
        )?;
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
            refresh,
        })
    }
    /// Bind the getTrack Query to this client.
    pub fn get_track(self: &Arc<Self>) -> GetTrackOperation {
        GetTrackOperation(self.clone())
    }
    /// Bind the searchTracks Query to this client.
    pub fn search_tracks(self: &Arc<Self>) -> SearchTracksOperation {
        SearchTracksOperation(self.clone())
    }
    /// Bind the getArtist Query to this client.
    pub fn get_artist(self: &Arc<Self>) -> GetArtistOperation {
        GetArtistOperation(self.clone())
    }
    /// Bind the listArtistAlbums Query to this client.
    pub fn list_artist_albums(self: &Arc<Self>) -> ListArtistAlbumsOperation {
        ListArtistAlbumsOperation(self.clone())
    }
    /// Bind the searchArtists Query to this client.
    pub fn search_artists(self: &Arc<Self>) -> SearchArtistsOperation {
        SearchArtistsOperation(self.clone())
    }
    /// Bind the getAlbum Query to this client.
    pub fn get_album(self: &Arc<Self>) -> GetAlbumOperation {
        GetAlbumOperation(self.clone())
    }
    /// Bind the listAlbumTracks Query to this client.
    pub fn list_album_tracks(self: &Arc<Self>) -> ListAlbumTracksOperation {
        ListAlbumTracksOperation(self.clone())
    }
    /// Bind the searchAlbums Query to this client.
    pub fn search_albums(self: &Arc<Self>) -> SearchAlbumsOperation {
        SearchAlbumsOperation(self.clone())
    }
    /// Bind the listUserPlaylists Query to this client.
    pub fn list_user_playlists(self: &Arc<Self>) -> ListUserPlaylistsOperation {
        ListUserPlaylistsOperation(self.clone())
    }
    /// Bind the searchPlaylists Query to this client.
    pub fn search_playlists(self: &Arc<Self>) -> SearchPlaylistsOperation {
        SearchPlaylistsOperation(self.clone())
    }
    /// Bind the getPlaylist Query to this client.
    pub fn get_playlist(self: &Arc<Self>) -> GetPlaylistOperation {
        GetPlaylistOperation(self.clone())
    }
    /// Bind the listPlaylistTracks Query to this client.
    pub fn list_playlist_tracks(self: &Arc<Self>) -> ListPlaylistTracksOperation {
        ListPlaylistTracksOperation(self.clone())
    }

    fn query<I, O: Default>(
        &self,
        call: &Call<'_>,
        input: &I,
        operation: &str,
        happy: &str,
        target: fn(&I) -> Option<String>,
        decode: fn(&[u8], &I) -> Option<O>,
    ) -> QueryAttempt<O> {
        let failure = |kind, message| Failure::new(kind, "spotify", operation, message);
        let branch = |name, kind, message| {
            QueryAttempt::branch(
                name,
                O::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, message, delay| QueryAttempt::retry(failure(kind, message), delay);
        let Some(path) = target(input) else {
            return branch(
                "defect",
                FailureKind::Validation,
                "Spotify resource input is invalid",
            );
        };
        let Ok(mut credential) = sdk::resolve_credential(&*self.credentials, call, &self.refresh)
        else {
            return branch(
                "defect",
                FailureKind::Authentication,
                "Spotify authorization is unavailable",
            );
        };
        let mut attempted_refresh = false;
        loop {
            let token = credential.access_token.reveal();
            if !providerhttp::is_header_safe_credential(token) {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Spotify authorization is unavailable",
                );
            }
            let request = ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
                .header("Authorization", format!("Bearer {token}"))
                .header("Accept", "application/json")
                .header("User-Agent", "superdurable-dex-spotify-connector/0.1");
            let Ok(mut response) = self.http.send_traced(&request) else {
                return retry(FailureKind::Availability, "Spotify is unavailable", 0.0);
            };
            let body = match providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            {
                Ok(body) => body,
                Err(ProviderHttpError::BodyTooLarge(_)) => {
                    return branch(
                        "invalidResponse",
                        FailureKind::ResponseTooLarge,
                        "Spotify response exceeds the configured size limit",
                    );
                }
                Err(_) => return retry(FailureKind::Availability, "Spotify is unavailable", 0.0),
            };
            match response.status() {
                401 => {
                    if !attempted_refresh
                        && self.credentials.supports_refresh_after_rejection()
                        && let Ok(next) = sdk::resolve_credential_after_rejection(
                            &*self.credentials,
                            call,
                            &self.refresh,
                        )
                        && providerhttp::is_header_safe_credential(next.access_token.reveal())
                    {
                        credential = next;
                        attempted_refresh = true;
                        continue;
                    }
                    return branch(
                        "authorizationRevoked",
                        FailureKind::Authentication,
                        "Spotify authorization is invalid or revoked",
                    );
                }
                403 => {
                    return branch(
                        "accessDenied",
                        FailureKind::Authorization,
                        "Spotify denied access to the resource",
                    );
                }
                404 => {
                    return branch(
                        "notFound",
                        FailureKind::NotFound,
                        "Spotify resource was not found",
                    );
                }
                429 => {
                    let delay = response
                        .headers()
                        .get("Retry-After")
                        .and_then(|text| text.trim().parse::<i64>().ok())
                        .filter(|n| *n > 0)
                        .map_or(60.0, |n| n.wrapping_mul(1_000_000_000) as f64 / 1e9);
                    return retry(
                        FailureKind::RateLimit,
                        "Spotify rate limit was reached",
                        delay,
                    );
                }
                500.. => return retry(FailureKind::Availability, "Spotify is unavailable", 0.0),
                200 => {}
                201..=299 if operation == "listPlaylistTracks" => {}
                _ => {
                    return branch(
                        "providerRejected",
                        FailureKind::ProviderRejection,
                        "Spotify rejected the resource query",
                    );
                }
            }
            return match decode(&body, input) {
                Some(output) => QueryAttempt::branch(happy, output, Receipt::default(), None),
                None => branch(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Spotify returned invalid resource metadata",
                ),
            };
        }
    }
}

fn parse_timeout(text: &str) -> Option<Duration> {
    let mut parts = text.strip_prefix('+').unwrap_or(text);
    if parts == "0" {
        return Some(Duration::ZERO);
    }
    if parts.is_empty() {
        return None;
    }
    let mut nanos = 0u64;
    while !parts.is_empty() {
        let length = parts
            .bytes()
            .take_while(|b| b.is_ascii_digit() || *b == b'.')
            .count();
        let (digits, tail) = parts.split_at(length);
        let (whole, fraction) = digits.split_once('.').unwrap_or((digits, ""));
        if (whole.is_empty() && fraction.is_empty())
            || !fraction.bytes().all(|b| b.is_ascii_digit())
        {
            return None;
        }
        let (unit, scale) = [
            ("ns", 1u64),
            ("us", 1_000),
            ("µs", 1_000),
            ("μs", 1_000),
            ("ms", 1_000_000),
            ("s", 1_000_000_000),
            ("m", 60_000_000_000),
            ("h", 3_600_000_000_000),
        ]
        .into_iter()
        .find(|(unit, _)| tail.starts_with(unit))?;
        let integer = if whole.is_empty() {
            0
        } else {
            whole.parse::<u64>().ok()?
        };
        let remainder = fraction
            .bytes()
            .rev()
            .fold(0, |n, b| (u64::from(b - b'0') * scale + n) / 10);
        nanos = nanos
            .checked_add(integer.checked_mul(scale)?)?
            .checked_add(remainder)?;
        parts = &tail[unit.len()..];
    }
    (nanos <= i64::MAX as u64).then_some(Duration::from_nanos(nanos))
}

/// The read-only getTrack operation bound to a Spotify Web API client.
pub struct GetTrackOperation(Arc<Client>);
impl Query for GetTrackOperation {
    type Input = GetTrackInput;
    type Output = TrackSummary;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTrack::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query(
            call,
            input,
            "getTrack",
            "found",
            request_paths::get_track,
            catalog::get_track,
        )
    }
}

/// Construct a getTrack Dex Step with the caller's connection and branch targets.
pub fn new_get_track_step<Input>(
    config: QueryStepConfig<Input, GetTrackOperation>,
) -> Result<QueryStep<Input, GetTrackOperation>, ValidationError> {
    if config.connection.provider != "spotify" {
        return Err(ValidationError::new("Spotify connection provider differs"));
    }
    QueryStep::new(config)
}

/// The read-only searchTracks operation bound to a Spotify Web API client.
pub struct SearchTracksOperation(Arc<Client>);
impl Query for SearchTracksOperation {
    type Input = SearchTracksInput;
    type Output = TrackSummaryPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchTracks::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query(
            call,
            input,
            "searchTracks",
            "listed",
            request_paths::search_tracks,
            catalog::search_tracks,
        )
    }
}

/// Construct a searchTracks Dex Step with the caller's connection and branch targets.
pub fn new_search_tracks_step<Input>(
    config: QueryStepConfig<Input, SearchTracksOperation>,
) -> Result<QueryStep<Input, SearchTracksOperation>, ValidationError> {
    if config.connection.provider != "spotify" {
        return Err(ValidationError::new("Spotify connection provider differs"));
    }
    QueryStep::new(config)
}

/// The read-only getArtist operation bound to a Spotify Web API client.
pub struct GetArtistOperation(Arc<Client>);
impl Query for GetArtistOperation {
    type Input = GetArtistInput;
    type Output = ArtistSummary;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetArtist::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query(
            call,
            input,
            "getArtist",
            "found",
            request_paths::get_artist,
            catalog::get_artist,
        )
    }
}

/// Construct a getArtist Dex Step with the caller's connection and branch targets.
pub fn new_get_artist_step<Input>(
    config: QueryStepConfig<Input, GetArtistOperation>,
) -> Result<QueryStep<Input, GetArtistOperation>, ValidationError> {
    if config.connection.provider != "spotify" {
        return Err(ValidationError::new("Spotify connection provider differs"));
    }
    QueryStep::new(config)
}

/// The read-only listArtistAlbums operation bound to a Spotify Web API client.
pub struct ListArtistAlbumsOperation(Arc<Client>);
impl Query for ListArtistAlbumsOperation {
    type Input = ListArtistAlbumsInput;
    type Output = AlbumSummaryPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListArtistAlbums::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query(
            call,
            input,
            "listArtistAlbums",
            "listed",
            request_paths::list_artist_albums,
            catalog::list_artist_albums,
        )
    }
}

/// Construct a listArtistAlbums Dex Step with the caller's connection and branch targets.
pub fn new_list_artist_albums_step<Input>(
    config: QueryStepConfig<Input, ListArtistAlbumsOperation>,
) -> Result<QueryStep<Input, ListArtistAlbumsOperation>, ValidationError> {
    if config.connection.provider != "spotify" {
        return Err(ValidationError::new("Spotify connection provider differs"));
    }
    QueryStep::new(config)
}

/// The read-only searchArtists operation bound to a Spotify Web API client.
pub struct SearchArtistsOperation(Arc<Client>);
impl Query for SearchArtistsOperation {
    type Input = SearchArtistsInput;
    type Output = ArtistSummaryPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchArtists::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query(
            call,
            input,
            "searchArtists",
            "listed",
            request_paths::search_artists,
            catalog::search_artists,
        )
    }
}

/// Construct a searchArtists Dex Step with the caller's connection and branch targets.
pub fn new_search_artists_step<Input>(
    config: QueryStepConfig<Input, SearchArtistsOperation>,
) -> Result<QueryStep<Input, SearchArtistsOperation>, ValidationError> {
    if config.connection.provider != "spotify" {
        return Err(ValidationError::new("Spotify connection provider differs"));
    }
    QueryStep::new(config)
}

/// The read-only getAlbum operation bound to a Spotify Web API client.
pub struct GetAlbumOperation(Arc<Client>);
impl Query for GetAlbumOperation {
    type Input = GetAlbumInput;
    type Output = AlbumSummary;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetAlbum::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query(
            call,
            input,
            "getAlbum",
            "found",
            request_paths::get_album,
            catalog::get_album,
        )
    }
}

/// Construct a getAlbum Dex Step with the caller's connection and branch targets.
pub fn new_get_album_step<Input>(
    config: QueryStepConfig<Input, GetAlbumOperation>,
) -> Result<QueryStep<Input, GetAlbumOperation>, ValidationError> {
    if config.connection.provider != "spotify" {
        return Err(ValidationError::new("Spotify connection provider differs"));
    }
    QueryStep::new(config)
}

/// The read-only listAlbumTracks operation bound to a Spotify Web API client.
pub struct ListAlbumTracksOperation(Arc<Client>);
impl Query for ListAlbumTracksOperation {
    type Input = ListAlbumTracksInput;
    type Output = AlbumTrackPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListAlbumTracks::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query(
            call,
            input,
            "listAlbumTracks",
            "listed",
            request_paths::list_album_tracks,
            catalog::list_album_tracks,
        )
    }
}

/// Construct a listAlbumTracks Dex Step with the caller's connection and branch targets.
pub fn new_list_album_tracks_step<Input>(
    config: QueryStepConfig<Input, ListAlbumTracksOperation>,
) -> Result<QueryStep<Input, ListAlbumTracksOperation>, ValidationError> {
    if config.connection.provider != "spotify" {
        return Err(ValidationError::new("Spotify connection provider differs"));
    }
    QueryStep::new(config)
}

/// The read-only searchAlbums operation bound to a Spotify Web API client.
pub struct SearchAlbumsOperation(Arc<Client>);
impl Query for SearchAlbumsOperation {
    type Input = SearchAlbumsInput;
    type Output = AlbumSummaryPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchAlbums::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query(
            call,
            input,
            "searchAlbums",
            "listed",
            request_paths::search_albums,
            catalog::search_albums,
        )
    }
}

/// Construct a searchAlbums Dex Step with the caller's connection and branch targets.
pub fn new_search_albums_step<Input>(
    config: QueryStepConfig<Input, SearchAlbumsOperation>,
) -> Result<QueryStep<Input, SearchAlbumsOperation>, ValidationError> {
    if config.connection.provider != "spotify" {
        return Err(ValidationError::new("Spotify connection provider differs"));
    }
    QueryStep::new(config)
}

/// The read-only listUserPlaylists operation bound to a Spotify Web API client.
pub struct ListUserPlaylistsOperation(Arc<Client>);
impl Query for ListUserPlaylistsOperation {
    type Input = ListUserPlaylistsInput;
    type Output = PlaylistSummaryPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListUserPlaylists::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query(
            call,
            input,
            "listUserPlaylists",
            "listed",
            request_paths::list_user_playlists,
            catalog::list_user_playlists,
        )
    }
}

/// Construct a listUserPlaylists Dex Step with the caller's connection and branch targets.
pub fn new_list_user_playlists_step<Input>(
    config: QueryStepConfig<Input, ListUserPlaylistsOperation>,
) -> Result<QueryStep<Input, ListUserPlaylistsOperation>, ValidationError> {
    if config.connection.provider != "spotify" {
        return Err(ValidationError::new("Spotify connection provider differs"));
    }
    QueryStep::new(config)
}

/// The read-only searchPlaylists operation bound to a Spotify Web API client.
pub struct SearchPlaylistsOperation(Arc<Client>);
impl Query for SearchPlaylistsOperation {
    type Input = SearchPlaylistsInput;
    type Output = PlaylistSummaryPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchPlaylists::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query(
            call,
            input,
            "searchPlaylists",
            "listed",
            request_paths::search_playlists,
            catalog::search_playlists,
        )
    }
}

/// Construct a searchPlaylists Dex Step with the caller's connection and branch targets.
pub fn new_search_playlists_step<Input>(
    config: QueryStepConfig<Input, SearchPlaylistsOperation>,
) -> Result<QueryStep<Input, SearchPlaylistsOperation>, ValidationError> {
    if config.connection.provider != "spotify" {
        return Err(ValidationError::new("Spotify connection provider differs"));
    }
    QueryStep::new(config)
}

/// The read-only getPlaylist operation bound to a Spotify Web API client.
pub struct GetPlaylistOperation(Arc<Client>);
impl Query for GetPlaylistOperation {
    type Input = GetPlaylistInput;
    type Output = PlaylistSummary;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetPlaylist::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query(
            call,
            input,
            "getPlaylist",
            "found",
            request_paths::get_playlist,
            catalog::get_playlist,
        )
    }
}

/// Construct a getPlaylist Dex Step with the caller's connection and branch targets.
pub fn new_get_playlist_step<Input>(
    config: QueryStepConfig<Input, GetPlaylistOperation>,
) -> Result<QueryStep<Input, GetPlaylistOperation>, ValidationError> {
    if config.connection.provider != "spotify" {
        return Err(ValidationError::new("Spotify connection provider differs"));
    }
    QueryStep::new(config)
}

/// The read-only listPlaylistTracks operation bound to a Spotify Web API client.
pub struct ListPlaylistTracksOperation(Arc<Client>);
impl Query for ListPlaylistTracksOperation {
    type Input = ListPlaylistTracksInput;
    type Output = PlaylistTrackPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListPlaylistTracks::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.query(
            call,
            input,
            "listPlaylistTracks",
            "listed",
            request_paths::list_playlist_tracks,
            catalog::list_playlist_tracks,
        )
    }
}

/// Construct a listPlaylistTracks Dex Step with the caller's connection and branch targets.
pub fn new_list_playlist_tracks_step<Input>(
    config: QueryStepConfig<Input, ListPlaylistTracksOperation>,
) -> Result<QueryStep<Input, ListPlaylistTracksOperation>, ValidationError> {
    if config.connection.provider != "spotify" {
        return Err(ValidationError::new("Spotify connection provider differs"));
    }
    QueryStep::new(config)
}
