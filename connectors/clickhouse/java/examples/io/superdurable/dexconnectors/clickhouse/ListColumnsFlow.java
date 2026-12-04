// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.clickhouse.ListColumnsFlow.TableSchemaRequest;
import io.superdurable.dexconnectors.clickhouse.MetadataSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Inspect columns in their declared table order. */
public final class ListColumnsFlow implements Flow<TableSchemaRequest> {
    /** Form input for this ClickHouse Flow. */
    public static final class TableSchemaRequest {
        /** Exact ClickHouse database name. */
        public String database;

        /** Exact ClickHouse table name. */
        public String table;

        /** Create a request for Dex Web. */
        public TableSchemaRequest() {}

        /** Select the metadata to read. */
        public TableSchemaRequest(String database, String table) {
            this.database = database;
            this.table = table;
        }
    }

    private final QueryStep<TableSchemaRequest, ListColumnsInput, ColumnsPage, ListColumnsResult>
            query;
    private final ReturnColumnsPage complete = new ReturnColumnsPage();

    /** Bind the ClickHouse query when the Worker registers this Flow. */
    public ListColumnsFlow(Query<ListColumnsInput, ColumnsPage> operation) {
        query =
                new QueryStep<TableSchemaRequest, ListColumnsInput, ColumnsPage, ListColumnsResult>(
                        MetadataSteps.newListColumnsStep(
                                        "ListColumns",
                                        TableSchemaRequest.class,
                                        new StepAnnotations(
                                                "metadata",
                                                "ClickHouse metadata",
                                                "Inspect columns in their declared table order."),
                                        operation,
                                        new ConnectionRef("clickhouse", "clickhouse"),
                                        input -> new ListColumnsInput(input.database, input.table))
                                .branch("listed", ReturnColumnsPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaClickHouseListColumns";
    }

    @Override
    public StepList<TableSchemaRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:metadata group-label:"ClickHouse metadata"
    // dex:explanation text:"Return the ClickHouse result."
    public static final class ReturnColumnsPage implements Step<ListColumnsResult> {
        @Override
        public Class<ListColumnsResult> getInputType() {
            return ListColumnsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListColumnsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
