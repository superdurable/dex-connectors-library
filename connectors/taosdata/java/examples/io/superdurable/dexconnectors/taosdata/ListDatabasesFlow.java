// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.taosdata;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.taosdata.ListDatabasesFlow.DatabaseCatalogRequest;
import io.superdurable.dexconnectors.taosdata.MetadataSteps.*;

/** List the databases visible to the connected account. */
public final class ListDatabasesFlow implements Flow<DatabaseCatalogRequest> {
    /** Form input for this TDengine Flow. */
    @com.fasterxml.jackson.databind.annotation.JsonSerialize
    public static final class DatabaseCatalogRequest {
        /** Create a request for Dex Web. */
        public DatabaseCatalogRequest() {}
    }

    private final QueryStep<
                    DatabaseCatalogRequest,
                    ListDatabasesInput,
                    ListDatabasesOutput,
                    ListDatabasesResult>
            query;
    private final ReturnListDatabasesOutput complete = new ReturnListDatabasesOutput();

    /** Bind the TDengine query when the Worker registers this Flow. */
    public ListDatabasesFlow(Query<ListDatabasesInput, ListDatabasesOutput> operation) {
        query =
                new QueryStep<
                        DatabaseCatalogRequest,
                        ListDatabasesInput,
                        ListDatabasesOutput,
                        ListDatabasesResult>(
                        MetadataSteps.newListDatabasesStep(
                                        "ListDatabases",
                                        DatabaseCatalogRequest.class,
                                        new StepAnnotations(
                                                "metadata",
                                                "TDengine metadata",
                                                "List the databases visible to the connected"
                                                        + " account."),
                                        operation,
                                        new ConnectionRef("taosdata", "taosdata"),
                                        input -> new ListDatabasesInput())
                                .branch("listed", ReturnListDatabasesOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTDengineListDatabases";
    }

    @Override
    public StepList<DatabaseCatalogRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:metadata group-label:"TDengine metadata"
    // dex:explanation text:"Return the TDengine result."
    public static final class ReturnListDatabasesOutput implements Step<ListDatabasesResult> {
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
