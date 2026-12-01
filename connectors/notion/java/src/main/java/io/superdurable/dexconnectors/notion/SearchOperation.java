// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.notion.NotionClient.RequestFailure;
import io.superdurable.dexconnectors.notion.NotionClient.Response;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

final class SearchOperation implements Query<SearchInput, SearchOutput> {
    private static final String OPERATION = "search";
    private static final SearchOutput EMPTY = new SearchOutput(Collections.emptyList(), "", false);
    private final NotionClient client;

    SearchOperation(NotionClient client) {
        this.client = client;
    }

    @Override
    public QueryDefinition definition() {
        return NotionClient.queryDefinition(OPERATION);
    }

    @Override
    public QueryAttempt<SearchOutput> invoke(Call call, SearchInput input) throws InterruptedException {
        try {
            ObjectNode payload = request(input);
            Response response = client.openRead(call).read("POST", "/search", Collections.emptyMap(), payload, "");
            Receipt receipt = response.receipt("");
            SearchOutput result = decode(response, payload.path("page_size").intValue(), receipt);
            if (result.matches.isEmpty() && !payload.has("start_cursor")) {
                Failure noMatch = new Failure(FailureKind.NOT_FOUND, NotionClient.ID, OPERATION,
                        "No shared Notion page or data source matched the title");
                return QueryAttempt.branch("noMatch", result, receipt, noMatch);
            }
            return QueryAttempt.branch("searched", result, receipt, null);
        } catch (RequestFailure failure) {
            String branch = "notFound".equals(failure.branch) ? "providerRejected" : failure.branch;
            return failure.query(OPERATION, branch, EMPTY);
        }
    }

    private static ObjectNode request(SearchInput input) throws RequestFailure {
        String title = NotionRecords.trim(input.query);
        long size = input.pageSize == 0 ? 20 : input.pageSize;
        if (title.codePointCount(0, title.length()) > 1000 || size < 1 || size > 100)
            throw RequestFailure.invalidInput();
        ObjectNode body = NotionClient.JSON.createObjectNode().put("page_size", size);
        if (!title.isEmpty()) body.put("query", title);
        switch (input.objectType) {
            case "": break;
            case "page":
            case "data_source":
                body.putObject("filter").put("property", "object").put("value", input.objectType);
                break;
            default: throw RequestFailure.invalidInput();
        }
        switch (input.sortDirection) {
            case "": break;
            case "ascending":
            case "descending":
                body.putObject("sort").put("timestamp", "last_edited_time").put("direction", input.sortDirection);
                break;
            default: throw RequestFailure.invalidInput();
        }
        String start;
        try {
            start = NotionRecords.cursor(input.startCursor);
        } catch (IllegalArgumentException invalid) {
            throw RequestFailure.invalidInput();
        }
        if (!start.isEmpty()) body.put("start_cursor", start);
        return body;
    }

    private static SearchOutput decode(Response response, int size, Receipt receipt) throws RequestFailure {
        try {
            if (response.body.length == 0) throw RequestFailure.malformed(receipt);
            JsonNode document = NotionRecords.object(NotionClient.JSON.readTree(response.body));
            JsonNode results = NotionRecords.array(document.path("results"));
            if (results.size() > size) throw RequestFailure.malformed(receipt);
            String next = NotionRecords.cursor(NotionRecords.text(document, "next_cursor"));
            boolean hasMore = NotionRecords.bool(document, "has_more");
            List<SearchMatch> matches = new ArrayList<>();
            for (JsonNode result : results) {
                SearchMatch match = decodeMatch(NotionRecords.object(result));
                if (match != null) matches.add(match);
            }
            return new SearchOutput(matches, hasMore ? next : "", hasMore);
        } catch (IOException | IllegalArgumentException malformed) {
            throw RequestFailure.malformed(receipt);
        }
    }

    private static SearchMatch decodeMatch(JsonNode result) {
        String kind = NotionRecords.text(result, "object");
        String id = NotionRecords.text(result, "id");
        String url = NotionRecords.text(result, "url");
        NotionParent parent = NotionRecords.parent(result.path("parent"));
        String edited = NotionRecords.text(result, "last_edited_time");
        boolean trashed = NotionRecords.bool(result, "in_trash");
        String title = NotionRecords.plainText(result.path("title"));
        if ("page".equals(kind)) title = NotionRecords.pageTitle(result.path("properties"));
        else if (!"data_source".equals(kind)) return null;
        return new SearchMatch(kind, NotionRecords.id(id), title, url, parent, edited, trashed);
    }
}
