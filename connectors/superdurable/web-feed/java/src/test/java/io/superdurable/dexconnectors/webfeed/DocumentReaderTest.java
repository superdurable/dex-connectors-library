// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;

import okhttp3.*;

import org.junit.jupiter.api.Test;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.zip.GZIPOutputStream;

class DocumentReaderTest {
    private static WebFeedClient reader(byte[] body, String media) {
        WebFeedClient.Config config =
                new WebFeedClient.Config(Duration.ofSeconds(3), 1024, 1024, "Reader");
        return new WebFeedClient(
                config,
                Clock.systemUTC(),
                request ->
                        new Response.Builder()
                                .protocol(Protocol.HTTP_1_1)
                                .request(request)
                                .code(200)
                                .message("fixture")
                                .header("Content-Type", media)
                                .body(ResponseBody.create(null, body))
                                .build());
    }

    @Test
    void returnsMetadataFromBoundedPrefix() throws Exception {
        byte[] body = new byte[1200];
        Arrays.fill(body, (byte) ' ');
        byte[] start = "<title>First</title>".getBytes(StandardCharsets.UTF_8);
        System.arraycopy(start, 0, body, 0, start.length);
        QueryAttempt<PageMetadata> result =
                reader(body, "text/html")
                        .readPageMetadata()
                        .invoke(null, new ReadPageMetadataInput("https://example.com/page"));
        assertTrue(result.getValue().isTruncated);
        assertEquals("First", result.getValue().title);
    }

    @Test
    void limitsUncompressedFeeds() throws Exception {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        try (GZIPOutputStream zipped = new GZIPOutputStream(bytes)) {
            zipped.write(new byte[65536]);
        }
        QueryAttempt<Feed> attempt =
                reader(bytes.toByteArray(), "application/gzip")
                        .readFeed()
                        .invoke(null, new ReadFeedInput("https://example.com/feed", "", "", 0, 0));
        assertEquals("invalidResponse", attempt.getBranch());
        assertEquals(FailureKind.RESPONSE_TOO_LARGE, attempt.getFailure().getKind());
    }

    @Test
    void refusesPrivateRedirectBeforeDispatch() throws Exception {
        AtomicInteger sends = new AtomicInteger();
        WebFeedClient client =
                new WebFeedClient(
                        new WebFeedClient.Config(),
                        Clock.systemUTC(),
                        request -> {
                            sends.incrementAndGet();
                            return new Response.Builder()
                                    .protocol(Protocol.HTTP_1_1)
                                    .request(request)
                                    .code(302)
                                    .message("redirect")
                                    .header("Location", "http://127.0.0.1/")
                                    .body(ResponseBody.create(null, ""))
                                    .build();
                        });
        assertEquals(
                "unreachable",
                client.readFeed()
                        .invoke(null, new ReadFeedInput("https://example.com/feed", "", "", 0, 0))
                        .getBranch());
        assertEquals(1, sends.get());
    }

    @Test
    void preservesNanosecondsAcrossOffsets() {
        assertEquals(
                "2026-11-10T11:00:00.000000017Z",
                DocumentText.date("2026-11-10T09:00:00.000000017-02:00"));
    }
}
