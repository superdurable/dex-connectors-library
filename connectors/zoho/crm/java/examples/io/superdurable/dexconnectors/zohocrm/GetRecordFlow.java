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

/** Read one Zoho CRM record by ID. */
public final class GetRecordFlow implements Flow<GetRecordFlow.Request> {
    private final Query<GetRecordInput, ZohoRecord> operation;

    /** Bind the Zoho CRM query when registering the Flow. */
    public GetRecordFlow(Query<GetRecordInput, ZohoRecord> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaZohoCrmGetRecord";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadRecord(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Module API name such as Deals. */
        public String module;

        /** Numeric record ID. */
        public String recordId;

        /** Field API names. A blank list reads all fields. */
        public java.util.List<String> fields;
    }

    // dex:group group-id:zoho-crm group-label:"Zoho CRM"
    // dex:explanation text:"Read one Zoho CRM record by ID."
    public static final class ReadRecord implements Step<Request> {
        private final Query<GetRecordInput, ZohoRecord> operation;

        ReadRecord(Query<GetRecordInput, ZohoRecord> operation) {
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
            QueryResult<ZohoRecord> result = ZohoExampleOperations.read(
                    context, operation, new GetRecordInput(input.module, input.recordId, input.fields));
            if (!"found".equals(result.getBranch())) {
                return StepDecision.forceFail("Zoho CRM getRecord selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
