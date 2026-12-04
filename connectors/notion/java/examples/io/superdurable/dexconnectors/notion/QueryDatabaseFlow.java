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
import java.util.ArrayList;
import java.util.List;

/** Read one filtered page of rows from a Notion data source. */
public final class QueryDatabaseFlow implements Flow<QueryDatabaseFlow.Request> {
    private final Query<QueryDatabaseInput, QueryDatabaseOutput> operation;

    /** Bind the Notion Query when registering the Flow. */
    public QueryDatabaseFlow(Query<QueryDatabaseInput, QueryDatabaseOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaNotionQueryDatabase";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new QueryDatabaseRowsStep(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Query parameters accepted when the Flow starts. */
    public static final class Request {
        /** Data source ID from Notion. */
        public String dataSourceId;
        /** Database ID or link when the database contains one data source. */
        public String databaseId;
        /** Optional text-property filter. */
        public TextFilter filter;
        /** Optional sort criteria. */
        public List<Sort> sorts;
        /** Optional property names or IDs to retain. */
        public List<String> properties;
        /** Optional number of rows per page. */
        public Long pageSize;
        /** Cursor from the preceding page. */
        public String startCursor;
    }

    /** A text filter for this example Flow. */
    public static final class TextFilter {
        /** Notion property name or ID. */
        public String property;
        /** Filter type, such as title or rich_text. */
        public String type;
        /** Text condition, such as contains. */
        public String condition;
        /** Text to compare. */
        public String text;
    }

    /** One sort by a property or page timestamp. */
    public static final class Sort {
        /** Notion property name or ID. */
        public String property;
        /** created_time or last_edited_time. */
        public String timestamp;
        /** ascending or descending. */
        public String direction;
    }

    // dex:group group-id:notion group-label:"Notion"
    // dex:explanation text:"Resolve the Notion data source and read one filtered page of rows."
    public static final class QueryDatabaseRowsStep implements Step<Request> {
        private final Query<QueryDatabaseInput, QueryDatabaseOutput> operation;

        QueryDatabaseRowsStep(Query<QueryDatabaseInput, QueryDatabaseOutput> operation) {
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
            TextFilter filter = input.filter;
            QueryFilter queryFilter = filter == null ? null
                    : QueryFilter.text(filter.property, filter.type, filter.condition, filter.text);
            List<QuerySort> sorts = new ArrayList<>();
            if (input.sorts != null)
                for (Sort sort : input.sorts) sorts.add(new QuerySort(sort.property, sort.timestamp, sort.direction));
            QueryDatabaseInput request = new QueryDatabaseInput(input.dataSourceId, input.databaseId, queryFilter,
                    sorts, input.properties, input.pageSize == null ? 0 : input.pageSize, input.startCursor);
            QueryResult<QueryDatabaseOutput> result = NotionExampleOperations.read(context, operation, request);
            if (!"queried".equals(result.getBranch()))
                return StepDecision.forceFail("Notion database query selected " + result.getBranch());
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
