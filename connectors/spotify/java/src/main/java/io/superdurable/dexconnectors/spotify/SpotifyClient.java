// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;
import java.util.function.Function;

/** Bind Spotify reads to a caller-owned transport and renewable OAuth credential source. */
public final class SpotifyClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = resource("refresh-authorization.json");
    private final CredentialProvider<SpotifyCredentials> credentials;
    private final ManifestCredentialRefreshDriver<SpotifyCredentials> refresh;
    private final String endpoint;
    private final ProviderHttpTransport transport;
    private final long maximumBytes;

    /**
     * Bind an HTTPS or loopback API root, a positive byte limit, and the transport shared with
     * token renewal.
     */
    public SpotifyClient(
            CredentialProvider<SpotifyCredentials> credentials,
            String endpoint,
            ProviderHttpTransport transport,
            long maximumBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.endpoint = ProviderHttp.validateBaseUrl(endpoint);
        this.transport = Objects.requireNonNull(transport);
        if (maximumBytes <= 0)
            throw new IllegalArgumentException("Spotify response limit must be positive");
        this.maximumBytes = maximumBytes;
        this.refresh =
                new ManifestCredentialRefreshDriver<>(
                        "Spotify",
                        AUTHORIZATION,
                        SpotifyCredentials.FIELDS,
                        transport,
                        Collections.emptyMap(),
                        Instant::now);
    }

    /**
     * Load the named Spotify connection and use a bounded HTTP client with the configured timeout.
     */
    public static SpotifyClient fromProject(LoadedProject project, String name) {
        return bind(project, name, null);
    }

    /** Load the same connection with a caller-supplied API and OAuth transport. */
    public static SpotifyClient fromProject(
            LoadedProject project, String name, ProviderHttpTransport transport) {
        return bind(project, name, Objects.requireNonNull(transport));
    }

    private static SpotifyClient bind(
            LoadedProject project, String name, ProviderHttpTransport transport) {
        ConnectionConfiguration selected = null;
        for (ConnectionConfiguration entry : project.getConfiguration().getConnections()) {
            if (!"spotify".equals(entry.getConnectorId())
                    || !name.equals(entry.getConnectionName())) continue;
            if (selected != null || !"spotify".equals(entry.getProvider()))
                throw new IllegalArgumentException("Invalid Spotify project connection");
            selected = entry;
        }
        if (selected == null)
            throw new IllegalArgumentException("Missing Spotify project connection");
        String endpoint = "https://api.spotify.com/v1";
        long timeout = 15000000000L, maximum = 4194304L;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "endpoint":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Spotify endpoint");
                    if (!value.textValue().isEmpty()) endpoint = value.textValue();
                    break;
                case "timeout":
                    timeout = timeoutNanos(value, timeout);
                    break;
                case "maxResponseBytes":
                    maximum = positiveSetting(value, maximum);
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Spotify setting");
            }
        }
        ProviderHttpTransport http =
                transport != null
                        ? transport
                        : new ProviderHttpClient(
                                Duration.ofNanos(timeout),
                                endpoint.startsWith("http://")
                                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                        : AddressPolicy.PUBLIC_HTTPS);
        return new SpotifyClient(
                SpotifyCredentials.fromProject(project, name), endpoint, http, maximum);
    }

    private static final java.util.regex.Pattern DURATION_PART =
            java.util.regex.Pattern.compile(
                    "([0-9]+(?:\\.[0-9]*)?|\\.[0-9]+)(ns|us|µs|μs|ms|s|m|h)");

    private static long timeoutNanos(JsonNode value, long fallback) {
        if (!value.isTextual()) return positiveSetting(value, fallback);
        String source = value.textValue();
        if (source.isEmpty() || source.equals("0") || source.equals("+0")) return fallback;
        java.util.regex.Matcher parts = DURATION_PART.matcher(source);
        long nanos = 0;
        int offset = source.startsWith("+") ? 1 : 0;
        if (offset == source.length())
            throw new IllegalArgumentException("Invalid Spotify timeout");
        try {
            while (offset < source.length()) {
                parts.region(offset, source.length());
                if (!parts.lookingAt())
                    throw new IllegalArgumentException("Invalid Spotify timeout");
                long scale;
                switch (parts.group(2)) {
                    case "h":
                        scale = 3600000000000L;
                        break;
                    case "m":
                        scale = 60000000000L;
                        break;
                    case "s":
                        scale = 1000000000L;
                        break;
                    case "ms":
                        scale = 1000000;
                        break;
                    case "ns":
                        scale = 1;
                        break;
                    default:
                        scale = 1000;
                }
                long component =
                        new java.math.BigDecimal(parts.group(1))
                                .multiply(java.math.BigDecimal.valueOf(scale))
                                .toBigInteger()
                                .longValueExact();
                nanos = Math.addExact(nanos, component);
                offset = parts.end();
            }
        } catch (ArithmeticException overflow) {
            throw new IllegalArgumentException("Invalid Spotify timeout", overflow);
        }
        return nanos == 0 ? fallback : nanos;
    }

    private static long positiveSetting(JsonNode value, long fallback) {
        if (value.isTextual() && value.textValue().isEmpty()) return fallback;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid Spotify numeric setting");
        return value.longValue() == 0 ? fallback : value.longValue();
    }

    /** Bind the getTrack Query. Provider calls occur during Step execution. */
    public Query<GetTrackInput, TrackSummary> getTrack() {
        return new CatalogQuery<>("getTrack", TrackSummary.class, SpotifyTargets::getTrack);
    }

    /** Bind the searchTracks Query. Provider calls occur during Step execution. */
    public Query<SearchTracksInput, TrackSummaryPage> searchTracks() {
        return new CatalogQuery<>(
                "searchTracks", TrackSummaryPage.class, SpotifyTargets::searchTracks);
    }

    /** Bind the getArtist Query. Provider calls occur during Step execution. */
    public Query<GetArtistInput, ArtistSummary> getArtist() {
        return new CatalogQuery<>("getArtist", ArtistSummary.class, SpotifyTargets::getArtist);
    }

    /** Bind the listArtistAlbums Query. Provider calls occur during Step execution. */
    public Query<ListArtistAlbumsInput, AlbumSummaryPage> listArtistAlbums() {
        return new CatalogQuery<>(
                "listArtistAlbums", AlbumSummaryPage.class, SpotifyTargets::listArtistAlbums);
    }

    /** Bind the searchArtists Query. Provider calls occur during Step execution. */
    public Query<SearchArtistsInput, ArtistSummaryPage> searchArtists() {
        return new CatalogQuery<>(
                "searchArtists", ArtistSummaryPage.class, SpotifyTargets::searchArtists);
    }

    /** Bind the getAlbum Query. Provider calls occur during Step execution. */
    public Query<GetAlbumInput, AlbumSummary> getAlbum() {
        return new CatalogQuery<>("getAlbum", AlbumSummary.class, SpotifyTargets::getAlbum);
    }

    /** Bind the listAlbumTracks Query. Provider calls occur during Step execution. */
    public Query<ListAlbumTracksInput, AlbumTrackPage> listAlbumTracks() {
        return new CatalogQuery<>(
                "listAlbumTracks", AlbumTrackPage.class, SpotifyTargets::listAlbumTracks);
    }

    /** Bind the searchAlbums Query. Provider calls occur during Step execution. */
    public Query<SearchAlbumsInput, AlbumSummaryPage> searchAlbums() {
        return new CatalogQuery<>(
                "searchAlbums", AlbumSummaryPage.class, SpotifyTargets::searchAlbums);
    }

    /** Bind the listUserPlaylists Query. Provider calls occur during Step execution. */
    public Query<ListUserPlaylistsInput, PlaylistSummaryPage> listUserPlaylists() {
        return new CatalogQuery<>(
                "listUserPlaylists", PlaylistSummaryPage.class, SpotifyTargets::listUserPlaylists);
    }

    /** Bind the searchPlaylists Query. Provider calls occur during Step execution. */
    public Query<SearchPlaylistsInput, PlaylistSummaryPage> searchPlaylists() {
        return new CatalogQuery<>(
                "searchPlaylists", PlaylistSummaryPage.class, SpotifyTargets::searchPlaylists);
    }

    /** Bind the getPlaylist Query. Provider calls occur during Step execution. */
    public Query<GetPlaylistInput, PlaylistSummary> getPlaylist() {
        return new CatalogQuery<>(
                "getPlaylist", PlaylistSummary.class, SpotifyTargets::getPlaylist);
    }

    /** Bind the listPlaylistTracks Query. Provider calls occur during Step execution. */
    public Query<ListPlaylistTracksInput, PlaylistTrackPage> listPlaylistTracks() {
        return new CatalogQuery<>(
                "listPlaylistTracks", PlaylistTrackPage.class, SpotifyTargets::listPlaylistTracks);
    }

    private final class CatalogQuery<I, O> implements Query<I, O> {
        private final String operation;
        private final QueryDefinition definition;
        private final Function<I, String> target;
        private final Class<O> type;
        private final O empty;

        CatalogQuery(String operation, Class<O> type, Function<I, String> target) {
            this.operation = operation;
            this.target = target;
            this.type = type;
            try {
                this.definition =
                        JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
                this.definition.validate();
                this.empty = JSON.treeToValue(JSON.createObjectNode(), type);
            } catch (IOException malformed) {
                throw new IllegalStateException("Invalid Spotify operation binding", malformed);
            }
        }

        public QueryDefinition definition() {
            return definition;
        }

        public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            String path;
            try {
                if (input == null) throw new IllegalArgumentException();
                path = target.apply(input);
            } catch (IllegalArgumentException invalid) {
                return branch(
                        "defect", FailureKind.VALIDATION, "Spotify resource input is invalid");
            }
            String token;
            try {
                token =
                        Credentials.resolveCredential(credentials, call, refresh)
                                .accessToken
                                .reveal();
            } catch (IOException | RuntimeException invalid) {
                return branch(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Spotify authorization is unavailable or revoked");
            }
            if (!ProviderHttp.isHeaderSafeCredential(token))
                return branch(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Spotify authorization is unavailable or revoked");
            for (int attempt = 0; attempt < 2; attempt++) {
                ProviderHttpRequest request =
                        ProviderHttpRequest.newBuilder("GET", endpoint + path)
                                .header("Authorization", "Bearer " + token)
                                .header("Accept", "application/json")
                                .header("User-Agent", "superdurable-dex-spotify-connector/0.1")
                                .build();
                try (ProviderHttpResponse response = transport.send(request)) {
                    byte[] body = response.readBoundedBody(maximumBytes);
                    int status = response.getStatusCode();
                    if (status == 401
                            && attempt == 0
                            && credentials instanceof RejectedCredentialRefreshingProvider) {
                        try {
                            String replacement =
                                    Credentials.resolveCredentialAfterRejection(
                                                    credentials, call, refresh)
                                            .accessToken
                                            .reveal();
                            if (ProviderHttp.isHeaderSafeCredential(replacement)) {
                                token = replacement;
                                continue;
                            }
                        } catch (IOException | RuntimeException rejected) {
                            /* Keep the provider's rejection when the host cannot renew. */
                        }
                    }
                    if (status == 401)
                        return branch(
                                "authorizationRevoked",
                                FailureKind.AUTHENTICATION,
                                "Spotify authorization is invalid or revoked");
                    if (status == 403)
                        return branch(
                                "accessDenied",
                                FailureKind.AUTHORIZATION,
                                "Spotify denied access to the resource");
                    if (status == 404)
                        return branch(
                                "notFound",
                                FailureKind.NOT_FOUND,
                                "Spotify resource was not found");
                    if (status == 429)
                        return retry(
                                FailureKind.RATE_LIMIT,
                                "Spotify rate limit was reached",
                                retryDelay(response.getHeaders().first("Retry-After")));
                    if (status >= 500)
                        return retry(
                                FailureKind.AVAILABILITY, "Spotify is unavailable", Duration.ZERO);
                    if (status != 200
                            && !("listPlaylistTracks".equals(operation)
                                    && status >= 200
                                    && status < 300))
                        return branch(
                                "providerRejected",
                                FailureKind.PROVIDER_REJECTION,
                                "Spotify rejected the resource query");
                    try {
                        JsonNode output = SpotifyReports.decode(operation, path, body);
                        O result = JSON.treeToValue(output, type);
                        return QueryAttempt.branch(
                                operation.startsWith("get") ? "found" : "listed",
                                result,
                                Receipt.empty());
                    } catch (IOException | IllegalArgumentException malformed) {
                        return branch(
                                "invalidResponse",
                                FailureKind.PROTOCOL,
                                "Spotify returned invalid resource metadata");
                    }
                } catch (BodyTooLargeException overflow) {
                    return branch(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Spotify response exceeds the configured size limit");
                } catch (IOException | AddressRefusalException unavailable) {
                    return retry(FailureKind.AVAILABILITY, "Spotify is unavailable", Duration.ZERO);
                }
            }
            throw new IllegalStateException("Spotify request did not return");
        }

        private QueryAttempt<O> branch(String branch, FailureKind kind, String message) {
            return QueryAttempt.branch(
                    branch,
                    empty,
                    Receipt.empty(),
                    new Failure(kind, "spotify", operation, message));
        }

        private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return QueryAttempt.retry(new Failure(kind, "spotify", operation, message), delay);
        }
    }

    private static Duration retryDelay(String value) {
        if (value != null)
            try {
                long seconds = Long.parseLong(value.trim());
                if (seconds > 0) return Duration.ofNanos(seconds * 1000000000L);
            } catch (NumberFormatException ignored) {
                /* Spotify defaults rate-limit retries to one minute. */
            }
        return Duration.ofMinutes(1);
    }

    private static JsonNode resource(String name) {
        try (InputStream stream =
                SpotifyClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/spotify/" + name)) {
            return JSON.readTree(Objects.requireNonNull(stream));
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Spotify manifest resource", invalid);
        }
    }
}
