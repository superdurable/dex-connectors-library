// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.notion.NotionClient.RequestFailure;
import io.superdurable.dexconnectors.notion.NotionClient.Response;
import io.superdurable.dexconnectors.notion.NotionClient.Session;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Receipt;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import static io.superdurable.dexconnectors.notion.NotionRecords.*;

final class DataSourceSelection {
    private final String selectedId;
    private final boolean isDatabase;

    DataSourceSelection(String dataSourceId, String databaseId) {
        boolean hasDataSource = !trim(dataSourceId).isEmpty();
        boolean hasDatabase = !trim(databaseId).isEmpty();
        if (hasDataSource == hasDatabase) throw new IllegalArgumentException("Set one Notion data source or database");
        this.isDatabase = hasDatabase;
        this.selectedId = id(hasDatabase ? databaseId : dataSourceId);
    }

    String resolve(Session session) throws RequestFailure {
        if (!isDatabase) return selectedId;
        Response response = session.read("GET", "/databases/" + selectedId, Collections.emptyMap(), null, selectedId);
        Receipt receipt = response.receipt(selectedId);
        List<String> sources = new ArrayList<>();
        try {
            JsonNode database = object(NotionClient.JSON.readTree(response.body));
            JsonNode listed = array(database.path("data_sources"));
            text(database, "id");
            if (!"database".equals(text(database, "object")) || listed.size() > 100)
                throw RequestFailure.malformed(receipt);
            for (JsonNode source : listed) sources.add(id(text(object(source), "id")));
        } catch (IOException | IllegalArgumentException invalid) {
            throw RequestFailure.malformed(receipt);
        }
        if (sources.size() == 1) return sources.get(0);
        String message = sources.isEmpty() ? "This database has no data source the Notion connection can use. Set dataSourceId."
                : "This database has multiple Notion data sources. Select one and set dataSourceId.";
        throw RequestFailure.terminal("defect", FailureKind.VALIDATION, receipt).withMessage(message);
    }
}
