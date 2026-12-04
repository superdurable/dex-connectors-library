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
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;

/** Search one page of titles shared with the selected Notion connection. */
public final class SearchFlow implements Flow<SearchFlow.Request> {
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
            return NotionExampleOperations.stepOptions(operation.definition().getStepDefaults());
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            SearchInput search = new SearchInput(input.query, input.objectType, input.sortDirection,
                    input.pageSize == null ? 0 : input.pageSize, input.startCursor);
            QueryResult<SearchOutput> result = NotionExampleOperations.read(context, operation, search);
            if (!"searched".equals(result.getBranch()))
                return StepDecision.forceFail("Notion search selected " + result.getBranch());
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
