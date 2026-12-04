// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.databind.node.TextNode;
import java.util.Collections;
import java.util.List;
import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationResult;

/** Set the stage of one Zoho CRM deal. */
public final class UpdateRecordFlow implements Flow<UpdateRecordFlow.Request> {
    private final Mutation<UpdateRecordInput, UpdateRecordOutput> operation;

    /** Bind the Zoho CRM mutation when registering the Flow. */
    public UpdateRecordFlow(Mutation<UpdateRecordInput, UpdateRecordOutput> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaZohoCrmUpdateRecord";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new SetDealStage(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Numeric deal ID. */
        public String recordId;

        /** Exact Zoho CRM Stage picklist value. */
        public String stage;

        /** Optional automation names. An empty list uses provider defaults. */
        public List<String> triggers;

        /** True to skip all automation. */
        public boolean shouldSkipAutomation;
    }

    // dex:group group-id:zoho-crm group-label:"Zoho CRM"
    // dex:explanation text:"Set the stage of one Zoho CRM deal."
    public static final class SetDealStage implements Step<Request> {
        private final Mutation<UpdateRecordInput, UpdateRecordOutput> operation;

        SetDealStage(Mutation<UpdateRecordInput, UpdateRecordOutput> operation) {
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
            UpdateRecordInput write = new UpdateRecordInput("Deals", input.recordId,
                    Collections.singletonMap("Stage", TextNode.valueOf(input.stage)),
                    input.triggers, input.shouldSkipAutomation);
            MutationResult<UpdateRecordOutput> result = ZohoExampleOperations.write(context, operation, write);
            if (!"updated".equals(result.getBranch())) {
                return StepDecision.forceFail("Zoho CRM updateRecord selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
