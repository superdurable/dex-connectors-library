// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.clickhouse.ListDatabasesFlow.DatabaseCatalogRequest;
import io.superdurable.dexconnectors.clickhouse.MetadataSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List the databases visible to the connected account. */
public final class ListDatabasesFlow implements Flow<DatabaseCatalogRequest> {
    /** Form input for this ClickHouse Flow. */
    @com.fasterxml.jackson.databind.annotation.JsonSerialize
    public static final class DatabaseCatalogRequest {
        /** Create a request for Dex Web. */
        public DatabaseCatalogRequest() {}
    }

    private final QueryStep<
                    DatabaseCatalogRequest, ListDatabasesInput, DatabasesPage, ListDatabasesResult>
            query;
    private final ReturnDatabasesPage complete = new ReturnDatabasesPage();

    /** Bind the ClickHouse query when the Worker registers this Flow. */
    public ListDatabasesFlow(Query<ListDatabasesInput, DatabasesPage> operation) {
        query =
                new QueryStep<
                        DatabaseCatalogRequest,
                        ListDatabasesInput,
                        DatabasesPage,
                        ListDatabasesResult>(
                        MetadataSteps.newListDatabasesStep(
                                        "ListDatabases",
                                        DatabaseCatalogRequest.class,
                                        new StepAnnotations(
                                                "metadata",
                                                "ClickHouse metadata",
                                                "List the databases visible to the connected"
                                                    + " account."),
                                        operation,
                                        new ConnectionRef("clickhouse", "clickhouse"),
                                        input -> new ListDatabasesInput())
                                .branch("listed", ReturnDatabasesPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaClickHouseListDatabases";
    }

    @Override
    public StepList<DatabaseCatalogRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:metadata group-label:"ClickHouse metadata"
    // dex:explanation text:"Return the ClickHouse result."
    public static final class ReturnDatabasesPage implements Step<ListDatabasesResult> {
        @Override
        public Class<ListDatabasesResult> getInputType() {
            return ListDatabasesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListDatabasesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
