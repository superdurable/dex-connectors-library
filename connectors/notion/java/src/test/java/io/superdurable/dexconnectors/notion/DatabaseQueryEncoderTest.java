// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.OperationRef;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.Arrays;
import java.util.Collections;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class DatabaseQueryEncoderTest {
    private static final String SOURCE = "2a4d6f80-1b3c-4d5e-8f70-112233445566";

    @Test
    void encodesTypedValuesCompoundFiltersAndOrderedSorts() throws Exception {
        QueryFilter number = new QueryFilter("Score", "number", null, "greater_than_or_equal_to",
                null, 0.0, null, null, null, null, null);
        QueryFilter flag = new QueryFilter("Done", "checkbox", null, "equals",
                null, null, false, null, null, null, null);
        QueryFilter relative = new QueryFilter(null, null, "last_edited_time", "past_week",
                null, null, null, null, null, null, null);
        QueryFilter date = new QueryFilter("Due", "date", null, "on_or_after",
                null, null, null, " 2028-02-29 ", null, null, null);
        QueryFilter relation = new QueryFilter("Related", "relation", null, "contains",
                null, null, null, null, "1F3C9A2E5B7D4E8A9C0123456789ABCD", null, null);
        QueryFilter files = new QueryFilter("Files", "files", null, "is_not_empty",
                null, null, null, null, null, null, null);
        QueryFilter filter = QueryFilter.allOf(Arrays.asList(number, flag,
                QueryFilter.anyOf(Arrays.asList(relative, date, relation, files))));
        JsonNode expected = NotionClient.JSON.readTree("{\"and\":["
                + "{\"property\":\"Score\",\"number\":{\"greater_than_or_equal_to\":0.0}},"
                + "{\"property\":\"Done\",\"checkbox\":{\"equals\":false}},"
                + "{\"or\":[{\"timestamp\":\"last_edited_time\",\"last_edited_time\":{\"past_week\":{}}},"
                + "{\"property\":\"Due\",\"date\":{\"on_or_after\":\"2028-02-29\"}},"
                + "{\"property\":\"Related\",\"relation\":{\"contains\":\"1f3c9a2e-5b7d-4e8a-9c01-23456789abcd\"}},"
                + "{\"property\":\"Files\",\"files\":{\"is_not_empty\":true}}]}]}");
        assertEquals(expected, DatabaseQueryEncoder.filter(filter));
        assertEquals(NotionClient.JSON.readTree("[{\"property\":\"Name\",\"direction\":\"ascending\"},"
                + "{\"timestamp\":\"created_time\",\"direction\":\"descending\"}]"),
                DatabaseQueryEncoder.sorts(Arrays.asList(new QuerySort("Name", null, null),
                        new QuerySort(null, "created_time", "descending"))));
    }

    @Test
    void rejectsInvalidFilterValuesAndCompoundLimits() {
        QueryFilter title = QueryFilter.text("Name", "title", "contains", "Ada");
        assertThrows(IllegalArgumentException.class, () -> DatabaseQueryEncoder.filter(
                QueryFilter.allOf(Collections.emptyList())));
        assertThrows(IllegalArgumentException.class, () -> DatabaseQueryEncoder.filter(
                QueryFilter.allOf(Collections.singletonList(QueryFilter.anyOf(Collections.singletonList(
                        QueryFilter.allOf(Collections.singletonList(title))))))));
        assertThrows(IllegalArgumentException.class, () -> DatabaseQueryEncoder.filter(
                QueryFilter.anyOf(Arrays.asList(title, QueryFilter.allOf(Collections.nCopies(100, title))))));
        assertThrows(IllegalArgumentException.class, () -> DatabaseQueryEncoder.filter(
                new QueryFilter("A", "number", null, "equals", null, Double.NaN, null, null, null, null, null)));
        assertThrows(IllegalArgumentException.class, () -> DatabaseQueryEncoder.filter(
                new QueryFilter("A", "number", null, "equals", "surplus", 1.0, null, null, null, null, null)));
        assertThrows(IllegalArgumentException.class, () -> DatabaseQueryEncoder.filter(
                new QueryFilter("Due", "date", null, "equals", null, null, null, "2027-02-29", null, null, null)));
        assertThrows(IllegalArgumentException.class, () -> DatabaseQueryEncoder.sorts(
                Collections.singletonList(new QuerySort("Name", "created_time", "descending"))));
    }

    @Test
    void continuesUsingTheProviderCursorAndSurfacesTheQueryLimit() throws Exception {
        AtomicInteger requests = new AtomicInteger();
        NotionClient client = new NotionClient(new NotionConfig(null), ignored -> new SecretString("ntn_test_token_value"),
                request -> {
                    assertEquals("https://api.notion.com/v1/data_sources/" + SOURCE + "/query", request.getUrl());
                    JsonNode payload = NotionClient.JSON.readTree(request.getBody());
                    assertEquals(50, payload.path("page_size").intValue());
                    int index = requests.getAndIncrement();
                    assertTrue(index < 2);
                    assertEquals(index == 0 ? "" : "next-1", payload.path("start_cursor").asText(""));
                    String response = index == 0
                            ? "{\"results\":[],\"has_more\":true,\"next_cursor\":\"next-1\"}"
                            : "{\"results\":[],\"has_more\":false,\"request_status\":{\"incomplete_reason\":\"query_result_limit_reached\"}}";
                    return ProviderHttpResponse.buffered(200, ProviderHttpHeaders.EMPTY,
                            response.getBytes(StandardCharsets.UTF_8));
                }, Instant::now);
        OperationRef operation = new OperationRef("notion", "queryDatabase");
        Call call = Call.create(CallId.derive("database-query", "QueryRows-1", operation),
                new ConnectionRef("notion", "test"), operation, null, 1);
        QueryAttempt<QueryDatabaseOutput> first = client.queryDatabase().invoke(call,
                new QueryDatabaseInput(SOURCE, null, null, null, null, 0, null));
        assertEquals("queried", first.getBranch());
        assertTrue(first.getValue().hasMore);
        assertEquals("next-1", first.getValue().nextCursor);
        assertFalse(first.getValue().resultLimitReached);
        QueryAttempt<QueryDatabaseOutput> second = client.queryDatabase().invoke(call,
                new QueryDatabaseInput(first.getValue().dataSourceId, null, null, null, null, 0,
                        first.getValue().nextCursor));
        assertEquals("queried", second.getBranch());
        assertFalse(second.getValue().hasMore);
        assertEquals("", second.getValue().nextCursor);
        assertTrue(second.getValue().resultLimitReached);
        assertEquals(2, requests.get());
    }
}
