// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.projectconfig.KeyedSnapshot;
import io.superdurable.dexconnectors.sdk.projectconfig.KeyedSnapshotEntry;
import io.superdurable.dexconnectors.sdk.projectconfig.PollCursorState;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import io.superdurable.dexconnectors.sdk.trigger.TriggerContext;
import java.net.URI;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.Collections;
import org.junit.jupiter.api.Test;

class PageChangeFetcherTest {
    @Test void readsAGoCursorAndPrunesVersionsOutsideTheNextWindow() throws Exception {
        String cloud = ConnectorConformanceTest.CLOUD;
        String summary = "{\"results\":["
                + "{\"id\":\"600002\",\"type\":\"page\",\"title\":\"New edit\",\"version\":{\"number\":2,\"when\":\"2026-10-25T09:03:00Z\"}},"
                + "{\"id\":\"600003\",\"type\":\"page\",\"title\":\"Old edit\",\"version\":{\"number\":1,\"when\":\"2026-10-25T08:49:00Z\"}}],"
                + "\"_links\":{\"next\":\"/wiki/rest/api/content/search?cursor=out-of-window\"}}";
        String savedCql = "type = page AND space = \"OPS\" AND lastmodified >= \"2026-10-24 20:50\" ORDER BY lastmodified DESC";
        ConfluenceClient client = new ConfluenceClient("https://api.atlassian.com", cloud, 0,
                call -> new ConfluenceCredentials("fixture-client", new SecretString("fixture-secret"),
                        new SecretString("fixture-access"), new SecretString("fixture-refresh")),
                request -> {
                    String query = URI.create(request.getUrl()).getRawQuery();
                    assertEquals("cql=" + savedCql + "&limit=100&expand=space,version&cursor=current-page",
                            URLDecoder.decode(query, "UTF-8"));
                    return ProviderHttpResponse.buffered(200, ProviderHttpHeaders.EMPTY,
                            summary.getBytes(StandardCharsets.UTF_8));
                });
        Clock clock = Clock.fixed(Instant.parse("2026-10-25T09:06:00Z"), ZoneOffset.UTC);
        PageChangeFetcher fetcher = new PageChangeFetcher(client, new ConnectionRef("atlassian", "confluence"),
                new PageChangedTriggerConfiguration("98306", "OPS", "Operations"), clock);
        JsonNode saved = ConfluenceClient.JSON.readTree("{\"cloudId\":\"" + cloud
                + "\",\"spaceKey\":\"OPS\",\"scannedThrough\":\"2026-10-25T09:00:00Z\"}");
        ((com.fasterxml.jackson.databind.node.ObjectNode) saved).putObject("scan").put("cql", savedCql)
                .put("startedAt", "2026-10-25T09:05:00Z").put("searchCursor", "current-page");
        KeyedSnapshotEntry expired = new KeyedSnapshotEntry("600001", "dec28d5be9340b1c", 1,
                "{\"versionNumber\":3,\"lastModifiedAt\":\"2026-10-25T08:52:00Z\"}".getBytes(StandardCharsets.UTF_8));
        PollCursorState cursor = PollCursorState.newBuilder().token(saved.toString()).commitCount(1)
                .snapshot(new KeyedSnapshot(Collections.singletonList(expired))).build();

        PageChangeFetcher.Page page = fetcher.fetch(new TriggerContext(), cursor);
        assertFalse(page.hasMore);
        assertEquals(1, page.events.size());
        assertEquals("confluence-page-4ca2f546be7569e083bc559f0e23b4db", page.events.get(0).getId());
        assertEquals("updated", page.events.get(0).getPayload().changeKind);
        JsonNode token = ConfluenceClient.JSON.readTree(page.token);
        assertEquals("2026-10-25T09:05:00Z", token.required("scannedThrough").asText());
        assertFalse(token.has("scan"));
        assertEquals(1, page.snapshot.getEntries().size());
        assertEquals("600002", page.snapshot.getEntries().get(0).getKey());

        PageChangeFetcher differentSpace = new PageChangeFetcher(client, new ConnectionRef("atlassian", "confluence"),
                new PageChangedTriggerConfiguration("", "HR", ""), clock);
        assertThrows(PageChangeFetcher.InvalidCursor.class, () -> differentSpace.fetch(new TriggerContext(), cursor));
    }
}
