// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.OperationRef;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class PageContentReaderTest {
    private static final String ID = "1f3c9a2e-5b7d-4e8a-9c01-23456789abcd";
    private static final String PAGE = "/v1/pages/" + ID;
    private static final String BLOCKS = "/v1/blocks/" + ID + "/children";
    private static final String PAGE_BODY = "{\"object\":\"page\",\"id\":\"" + ID + "\"}";
    private static final String FIRST =
            "{\"results\":[{\"type\":\"numbered_list_item\",\"numbered_list_item\":{\"rich_text\":[{\"plain_text\":\"A\"}]}}],"
                    + "\"has_more\":true,\"next_cursor\":\"next-1\"}";

    @Test
    void carriesListNumberingAcrossPagesWhenUnicodeTextAndBlockBoundsAreReached() throws Exception {
        AtomicInteger sent = new AtomicInteger();
        NotionClient client = client(sent, "{\"results\":["
                + "{\"type\":\"numbered_list_item\",\"has_children\":true,\"numbered_list_item\":{\"rich_text\":[{\"plain_text\":\"🥑B\"}]}},"
                + "{\"type\":\"divider\",\"divider\":{}}],\"has_more\":true,\"next_cursor\":\"next-2\"}");
        QueryAttempt<GetPageOutput> attempt = client.getPage().invoke(call(), new GetPageInput(ID, false, 3, 9));
        assertEquals("found", attempt.getBranch());
        PageContent content = attempt.getValue().content;
        assertEquals("1. A\n2. 🥑", content.text);
        assertEquals(3, content.blockCount);
        assertEquals(1, content.skippedBlockCount);
        assertEquals(1, content.nestedBlockCount);
        assertTrue(content.hasMoreBlocks);
        assertTrue(content.textTruncated);
        assertEquals(3, sent.get());
    }

    @Test
    void reportsARepeatedProviderCursorWithoutReadingItAgain() throws Exception {
        AtomicInteger sent = new AtomicInteger();
        NotionClient client = client(sent, FIRST);
        QueryAttempt<GetPageOutput> attempt = client.getPage().invoke(call(), new GetPageInput(ID, false, 3, 9));
        assertEquals("invalidResponse", attempt.getBranch());
        assertEquals(FailureKind.PROTOCOL, attempt.getFailure().getKind());
        assertEquals(ID, attempt.getReceipt().getProviderObjectId());
        assertEquals(3, sent.get());
    }

    private static Call call() {
        OperationRef operation = new OperationRef("notion", "getPage");
        return Call.create(CallId.derive("get-page-blocks", "ReadPageStep-1", operation),
                new ConnectionRef("notion", "sample"), operation, null, 1);
    }

    private static NotionClient client(AtomicInteger requests, String second) {
        return new NotionClient(new NotionConfig(null), ignored -> new SecretString("ntn_test_token_value"), request -> {
            assertEquals("GET", request.getMethod());
            String body;
            String path;
            switch (requests.getAndIncrement()) {
                case 0: path = PAGE; body = PAGE_BODY; break;
                case 1: path = BLOCKS + "?page_size=3"; body = FIRST; break;
                case 2: path = BLOCKS + "?page_size=2&start_cursor=next-1"; body = second; break;
                default: throw new AssertionError("Unexpected request");
            }
            assertEquals("https://api.notion.com" + path, request.getUrl());
            return ProviderHttpResponse.buffered(200, ProviderHttpHeaders.EMPTY, body.getBytes(StandardCharsets.UTF_8));
        }, Instant::now);
    }
}
