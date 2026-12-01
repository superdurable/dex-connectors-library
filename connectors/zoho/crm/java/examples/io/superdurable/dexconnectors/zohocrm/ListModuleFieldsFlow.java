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

/** Read the field metadata for a Zoho CRM module. */
public final class ListModuleFieldsFlow implements Flow<ListModuleFieldsFlow.Request> {
    private final Query<ListModuleFieldsInput, ListModuleFieldsOutput> operation;

    /** Bind the Zoho CRM query when registering the Flow. */
    public ListModuleFieldsFlow(Query<ListModuleFieldsInput, ListModuleFieldsOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaZohoCrmListModuleFields";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadModuleFields(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Module API name such as Deals. */
        public String module;
    }

    // dex:group group-id:zoho-crm group-label:"Zoho CRM"
    // dex:explanation text:"Read the field metadata for a Zoho CRM module."
    public static final class ReadModuleFields implements Step<Request> {
        private final Query<ListModuleFieldsInput, ListModuleFieldsOutput> operation;

        ReadModuleFields(Query<ListModuleFieldsInput, ListModuleFieldsOutput> operation) {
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
            QueryResult<ListModuleFieldsOutput> result = ZohoExampleOperations.read(
                    context, operation, new ListModuleFieldsInput(input.module));
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("Zoho CRM listModuleFields selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
