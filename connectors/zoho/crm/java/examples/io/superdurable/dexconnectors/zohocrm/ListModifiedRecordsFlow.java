// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;

/** Read changes after a Zoho CRM watermark. */
public final class ListModifiedRecordsFlow implements Flow<ListModifiedRecordsFlow.Request> {
    private final Query<ListModifiedRecordsInput, ListModifiedRecordsOutput> operation;

    /** Bind the Zoho CRM query when registering the Flow. */
    public ListModifiedRecordsFlow(Query<ListModifiedRecordsInput, ListModifiedRecordsOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaZohoCrmListModifiedRecords";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadModifiedRecords(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Module API name such as Deals. */
        public String module;

        /** Fields to select. */
        public java.util.List<String> fields;

        /** RFC 3339 time, or blank when using a cursor. */
        public String modifiedSince;

        /** Previous page cursor, or blank for the first page. */
        public String cursor;

        /** Page size, or zero for the default. */
        public int limit;
    }

    // dex:group group-id:zoho-crm group-label:"Zoho CRM"
    // dex:explanation text:"Read changes after a Zoho CRM watermark."
    public static final class ReadModifiedRecords implements Step<Request> {
        private final Query<ListModifiedRecordsInput, ListModifiedRecordsOutput> operation;

        ReadModifiedRecords(Query<ListModifiedRecordsInput, ListModifiedRecordsOutput> operation) {
            this.operation = operation;
        }

        @Override
        public Class<Request> getInputType() {
            return Request.class;
        }

        @Override
        public StepOptions getStepOptions() {
            return ZohoExampleOperations.stepOptions(operation.definition().getStepDefaults());
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            QueryResult<ListModifiedRecordsOutput> result = ZohoExampleOperations.read(
                    context, operation, new ListModifiedRecordsInput(input.module, input.fields, input.modifiedSince, input.cursor, input.limit));
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("Zoho CRM listModifiedRecords selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
