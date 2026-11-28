// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.clickhouse.ListTablesFlow.TableCatalogRequest;
import io.superdurable.dexconnectors.clickhouse.MetadataSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List the tables in the selected database. */
public final class ListTablesFlow implements Flow<TableCatalogRequest> {
    /** Form input for this ClickHouse Flow. */
    public static final class TableCatalogRequest {
        /** Exact ClickHouse database name. */
        public String database;

        /** Create a request for Dex Web. */
        public TableCatalogRequest() {}

        /** Select the metadata to read. */
        public TableCatalogRequest(String database) {
            this.database = database;
        }
    }

    private final QueryStep<TableCatalogRequest, ListTablesInput, TablesPage, ListTablesResult>
            query;
    private final ReturnTablesPage complete = new ReturnTablesPage();

    /** Bind the ClickHouse query when the Worker registers this Flow. */
    public ListTablesFlow(Query<ListTablesInput, TablesPage> operation) {
        query =
                new QueryStep<TableCatalogRequest, ListTablesInput, TablesPage, ListTablesResult>(
                        MetadataSteps.newListTablesStep(
                                        "ListTables",
                                        TableCatalogRequest.class,
                                        new StepAnnotations(
                                                "metadata",
                                                "ClickHouse metadata",
                                                "List the tables in the selected database."),
                                        operation,
                                        new ConnectionRef("clickhouse", "clickhouse"),
                                        input -> new ListTablesInput(input.database))
                                .branch("listed", ReturnTablesPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaClickHouseListTables";
    }

    @Override
    public StepList<TableCatalogRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:metadata group-label:"ClickHouse metadata"
    // dex:explanation text:"Return the ClickHouse result."
    public static final class ReturnTablesPage implements Step<ListTablesResult> {
        @Override
        public Class<ListTablesResult> getInputType() {
            return ListTablesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListTablesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
