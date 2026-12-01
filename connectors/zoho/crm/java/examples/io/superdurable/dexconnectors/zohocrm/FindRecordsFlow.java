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

/** Find contacts by an email address. */
public final class FindRecordsFlow implements Flow<FindRecordsFlow.Request> {
    private final Query<FindRecordsInput, FindRecordsOutput> operation;

    /** Bind the Zoho CRM query when registering the Flow. */
    public FindRecordsFlow(Query<FindRecordsInput, FindRecordsOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaZohoCrmFindRecords";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new SearchContacts(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Contact email to match. */
        public String email;

        /** Page size, or zero for the default. */
        public int limit;

        /** Offset into matching contacts. */
        public int offset;
    }

    // dex:group group-id:zoho-crm group-label:"Zoho CRM"
    // dex:explanation text:"Find contacts by an email address."
    public static final class SearchContacts implements Step<Request> {
        private final Query<FindRecordsInput, FindRecordsOutput> operation;

        SearchContacts(Query<FindRecordsInput, FindRecordsOutput> operation) {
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
            QueryResult<FindRecordsOutput> result = ZohoExampleOperations.read(
                    context, operation, new FindRecordsInput("Contacts", java.util.Collections.singletonList("Email"),
                    java.util.Collections.singletonList(new RecordCondition("Email", "=",
                            new CoqlValue("text", input.email, null, false))),
                    new RecordSort("Email", true), input.limit, input.offset));
            if (!"found".equals(result.getBranch())) {
                return StepDecision.forceFail("Zoho CRM findRecords selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
