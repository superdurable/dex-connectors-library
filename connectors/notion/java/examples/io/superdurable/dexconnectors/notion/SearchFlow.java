// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.ConnectorOperations;
import io.superdurable.dexconnectors.sdk.ConnectorSteps;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import io.superdurable.dexconnectors.sdk.RetryException;
import io.superdurable.dexconnectors.sdk.StepDefaults;

/** Search one page of titles shared with the selected Notion connection. */
public final class SearchFlow implements Flow<SearchFlow.Request> {
    static final String CONNECTION_NAME = "notion-workspace";
    private final Query<SearchInput, SearchOutput> operation;

    /** Bind the Notion Search when registering this Flow. */
    public SearchFlow(Query<SearchInput, SearchOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaNotionSearch";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new SearchTitlesStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Optional local input accepted by the example. */
    public static final class Request {
        /** Title substring. Blank searches all shared items. */
        public String query;
        /** Notion object type. */
        public String objectType;
        /** Requested ordering by last edit time. */
        public String sortDirection;
        /** One page of up to 100 results. */
        public Long pageSize;
        /** Cursor from a preceding request with the same filters. */
        public String startCursor;
    }

    // dex:group group-id:notion group-label:"Notion"
    // dex:explanation text:"Search one page of shared Notion pages and data sources by title."
    public static final class SearchTitlesStep implements Step<Request> {
        private final Query<SearchInput, SearchOutput> operation;

        SearchTitlesStep(Query<SearchInput, SearchOutput> operation) {
            this.operation = operation;
        }

        @Override
        public Class<Request> getInputType() {
            return Request.class;
        }

        @Override
        public StepOptions getStepOptions() {
            StepDefaults defaults = operation.definition().getStepDefaults();
            return StepOptions.newBuilder().executeMethodTimeout(defaults.getExecuteMethodTimeout())
                    .executeDurability(defaults.toDexStepDurability())
                    .executeRetry(defaults.getExecuteRetry().toDexRetryPolicy(0)).build();
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            Call call = Call.forStep(context, new ConnectionRef("notion", CONNECTION_NAME),
                    operation.definition().getOperation(), 1);
            SearchInput search = new SearchInput(input.query, input.objectType, input.sortDirection,
                    input.pageSize == null ? 0 : input.pageSize, input.startCursor);
            QueryResult<SearchOutput> result;
            try {
                result = ConnectorOperations.runQuery(operation, call, search);
            } catch (RetryException retry) {
                throw ConnectorSteps.throwDexRetry(retry);
            } catch (InterruptedException interrupted) {
                Thread.currentThread().interrupt();
                throw new IllegalStateException("Notion search was interrupted", interrupted);
            }
            if (!"searched".equals(result.getBranch()))
                return StepDecision.forceFail("Notion search selected " + result.getBranch());
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
