// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;

@Tag("dex-dev")
class SpotifyWorkerTest {
    @TempDir Path directory;

    @Test
    void allQueriesRetryAndReturnRecordedMetadata() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/spotify/scenarios.json");
        Map<String, JsonNode> rows = new LinkedHashMap<>();
        for (JsonNode row :
                SpotifyClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios")) {
            String op = row.required("operation").asText(),
                    branch = row.required("expected").required("branch").asText();
            if (branch.equals("found") || branch.equals("listed")) {
                if (!rows.containsKey(op)
                        || Arrays.asList("searchArtistsLargeTotal", "playlistTrackPageExactCounts")
                                .contains(row.path("name").asText())) rows.put(op, row);
            }
        }
        assertEquals(12, rows.size());
        RecordedCatalog catalog = new RecordedCatalog(rows);
        SpotifyClient provider =
                SpotifyClient.fromProject(project(), "spotify-playlist-reader", catalog);
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        List<Flow<?>> flows = SpotifyWorker.flows(provider);
        Registry registry = new Registry(flows);
        FutureTask<Void> serving;
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        directory.resolve("blobs").toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            try (Worker worker =
                    new Worker(
                            registry,
                            cache,
                            WorkerOptions.newBuilder().serverAddress(address).build())) {
                serving =
                        new FutureTask<>(
                                () -> {
                                    worker.start();
                                    return null;
                                });
                new Thread(serving, "spotify-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                check(
                        client,
                        registered(flows, GetTrackFlow.class),
                        GetTrackFlow.Request.class,
                        rows.get("getTrack"),
                        TrackSummary.class);
                check(
                        client,
                        registered(flows, SearchTracksFlow.class),
                        SearchTracksFlow.Request.class,
                        rows.get("searchTracks"),
                        TrackSummaryPage.class);
                check(
                        client,
                        registered(flows, GetArtistFlow.class),
                        GetArtistFlow.Request.class,
                        rows.get("getArtist"),
                        ArtistSummary.class);
                check(
                        client,
                        registered(flows, ListArtistAlbumsFlow.class),
                        ListArtistAlbumsFlow.Request.class,
                        rows.get("listArtistAlbums"),
                        AlbumSummaryPage.class);
                check(
                        client,
                        registered(flows, SearchArtistsFlow.class),
                        SearchArtistsFlow.Request.class,
                        rows.get("searchArtists"),
                        ArtistSummaryPage.class);
                check(
                        client,
                        registered(flows, GetAlbumFlow.class),
                        GetAlbumFlow.Request.class,
                        rows.get("getAlbum"),
                        AlbumSummary.class);
                check(
                        client,
                        registered(flows, ListAlbumTracksFlow.class),
                        ListAlbumTracksFlow.Request.class,
                        rows.get("listAlbumTracks"),
                        AlbumTrackPage.class);
                check(
                        client,
                        registered(flows, SearchAlbumsFlow.class),
                        SearchAlbumsFlow.Request.class,
                        rows.get("searchAlbums"),
                        AlbumSummaryPage.class);
                check(
                        client,
                        registered(flows, ListUserPlaylistsFlow.class),
                        ListUserPlaylistsFlow.Request.class,
                        rows.get("listUserPlaylists"),
                        PlaylistSummaryPage.class);
                check(
                        client,
                        registered(flows, SearchPlaylistsFlow.class),
                        SearchPlaylistsFlow.Request.class,
                        rows.get("searchPlaylists"),
                        PlaylistSummaryPage.class);
                check(
                        client,
                        registered(flows, GetPlaylistFlow.class),
                        GetPlaylistFlow.Request.class,
                        rows.get("getPlaylist"),
                        PlaylistSummary.class);
                check(
                        client,
                        registered(flows, ListPlaylistTracksFlow.class),
                        ListPlaylistTracksFlow.Request.class,
                        rows.get("listPlaylistTracks"),
                        PlaylistTrackPage.class);
            }
            serving.get(30, TimeUnit.SECONDS);
        }
        assertEquals(13, catalog.requests);
    }

    private static <F extends Flow<?>> F registered(List<Flow<?>> flows, Class<F> type) {
        return flows.stream()
                .filter(type::isInstance)
                .map(type::cast)
                .findFirst()
                .orElseThrow(AssertionError::new);
    }

    private static <I, O> void check(
            Client client, Flow<I> flow, Class<I> input, JsonNode row, Class<O> output)
            throws Exception {
        String id = "spotify-" + UUID.randomUUID();
        client.startFlow(flow, id, SpotifyClient.JSON.treeToValue(row.required("input"), input));
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(40));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        JsonNode metadata =
                SpotifyClient.JSON.readTree(
                        SpotifyClient.JSON.writeValueAsBytes(result.getSingleOutput(output)));
        assertEquals(row.required("expected").required("output"), metadata);
    }

    private static final class RecordedCatalog implements ProviderHttpTransport {
        final Map<String, JsonNode> responses = new HashMap<>();
        boolean interrupted;
        int requests;

        RecordedCatalog(Map<String, JsonNode> rows) {
            for (JsonNode row : rows.values()) {
                JsonNode exchange = row.required("exchanges").get(0);
                Map<String, List<String>> params = new HashMap<>();
                exchange.path("query")
                        .fields()
                        .forEachRemaining(
                                field ->
                                        params.put(
                                                field.getKey(),
                                                Collections.singletonList(
                                                        field.getValue().get(0).asText())));
                String query = ProviderHttp.encodeQueryValues(params);
                responses.put(
                        "https://api.spotify.com"
                                + exchange.required("path").asText()
                                + (query.isEmpty() ? "" : "?" + query),
                        exchange);
            }
        }

        public synchronized ProviderHttpResponse send(ProviderHttpRequest request)
                throws java.io.IOException {
            requests++;
            assertEquals("GET", request.getMethod());
            assertEquals("Bearer one-use-token", request.getHeaders().get("Authorization"));
            JsonNode exchange = responses.get(request.getUrl());
            assertNotNull(exchange, request.getUrl());
            if (request.getUrl().contains("type=artist") && !interrupted) {
                interrupted = true;
                return ProviderHttpResponse.buffered(503, null, new byte[0]);
            }
            return ProviderHttpResponse.buffered(
                    200, null, exchange.required("body").asText().getBytes(StandardCharsets.UTF_8));
        }
    }

    static LoadedProject project() throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("spotify-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("access_token", "one-use-token")
                        .put("oauth_client_id", "example-id")
                        .put("oauth_client_secret", "example-secret")
                        .put("refresh_token", "example-refresh");
        new ConnectionStore(objects, scope)
                .replaceCredential(
                        new ConnectionKey("spotify", "spotify-playlist-reader"),
                        0,
                        new CredentialMaterial(credentials, null, "oauth2"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "spotify",
                        "spotify-playlist-reader",
                        "github.com/superdurable/dex-connectors-library/connectors/spotify/go",
                        "spotify",
                        json.createObjectNode()
                                .put("timeout", "14.5s500ms")
                                .put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
