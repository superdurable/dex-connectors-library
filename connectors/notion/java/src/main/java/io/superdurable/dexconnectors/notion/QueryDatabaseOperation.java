// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.notion.NotionClient.RequestFailure;
import io.superdurable.dexconnectors.notion.NotionClient.Response;
import io.superdurable.dexconnectors.notion.NotionClient.Session;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import static io.superdurable.dexconnectors.notion.NotionRecords.*;

final class QueryDatabaseOperation implements Query<QueryDatabaseInput, QueryDatabaseOutput> {
    private static final String OPERATION = "queryDatabase";
    private final NotionClient client;

    QueryDatabaseOperation(NotionClient client) {
        this.client = client;
    }

    @Override
    public QueryDefinition definition() {
        return NotionClient.queryDefinition(OPERATION);
    }

    @Override
    public QueryAttempt<QueryDatabaseOutput> invoke(Call call, QueryDatabaseInput input) throws InterruptedException {
        String dataSourceId = "";
        try {
            DataSourceSelection selection;
            ObjectNode payload;
            try {
                selection = new DataSourceSelection(input.dataSourceId, input.databaseId);
                payload = payload(input);
            } catch (IllegalArgumentException invalid) {
                throw RequestFailure.invalidInput()
                        .withMessage("Check the Notion data source selection, filter, sorts, properties, and pagination.");
            }
            Session session = client.openRead(call);
            dataSourceId = selection.resolve(session);
            Response response = session.read("POST", "/data_sources/" + dataSourceId + "/query",
                    Collections.singletonMap("filter_properties[]", input.properties), payload, dataSourceId);
            Receipt receipt = response.receipt(dataSourceId);
            QueryDatabaseOutput output = decode(response, dataSourceId, payload.path("page_size").intValue(), receipt);
            return QueryAttempt.branch("queried", output, receipt, null);
        } catch (RequestFailure failure) {
            return failure.query(OPERATION, failure.branch, new QueryDatabaseOutput(dataSourceId, null, "", false, false));
        }
    }

    private static ObjectNode payload(QueryDatabaseInput input) {
        long size = input.pageSize == 0 ? 50 : input.pageSize;
        if (size < 1 || size > 100) throw new IllegalArgumentException("Notion page size is out of range");
        if (input.properties.size() > 100 || !input.properties.stream().allMatch(NotionRecords::validPropertyName))
            throw new IllegalArgumentException("Invalid Notion property projection");
        ObjectNode body = NotionClient.JSON.createObjectNode().put("page_size", (int) size).put("result_type", "page");
        String next = cursor(input.startCursor);
        if (!next.isEmpty()) body.put("start_cursor", next);
        if (input.filter != null) body.set("filter", DatabaseQueryEncoder.filter(input.filter));
        if (!input.sorts.isEmpty()) body.set("sorts", DatabaseQueryEncoder.sorts(input.sorts));
        return body;
    }

    private static QueryDatabaseOutput decode(Response response, String dataSourceId, int requested, Receipt receipt)
            throws RequestFailure {
        try {
            if (response.body.length == 0) throw RequestFailure.malformed(receipt);
            JsonNode data = object(NotionClient.JSON.readTree(response.body));
            JsonNode values = array(data.path("results"));
            if (values.size() > requested) throw RequestFailure.malformed(receipt);
            String next = cursor(text(data, "next_cursor"));
            boolean more = bool(data, "has_more");
            JsonNode status = object(data.path("request_status"));
            text(status, "type");
            boolean limitReached = "query_result_limit_reached".equals(text(status, "incomplete_reason"));
            List<NotionPage> pages = new ArrayList<>(values.size());
            for (JsonNode row : values) pages.add(NotionPageReader.decode(row));
            return new QueryDatabaseOutput(dataSourceId, pages, more ? next : "", more, limitReached);
        } catch (IOException | IllegalArgumentException invalid) {
            throw RequestFailure.malformed(receipt);
        }
    }
}
