// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace the selected Close lead fields. */
public final class UpdateLeadFlow implements Flow<UpdateLeadInput> {
    private final MutationStep<UpdateLeadInput, UpdateLeadInput, Lead, UpdateLeadResult>
            replacement;
    private final ReturnLead complete = new ReturnLead();

    /** Bind the Close replacement when the Worker registers this Flow. */
    public UpdateLeadFlow(Mutation<UpdateLeadInput, Lead> operation) {
        replacement =
                new MutationStep<UpdateLeadInput, UpdateLeadInput, Lead, UpdateLeadResult>(
                        CloseSteps.newUpdateLeadStep(
                                        "UpdateLead",
                                        UpdateLeadInput.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Replace the selected Close lead fields."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("updated", ReturnLead.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseUpdateLead";
    }

    @Override
    public StepList<UpdateLeadInput> getSteps() {
        return StepList.startStep(replacement).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnLead implements Step<UpdateLeadResult> {
        @Override
        public Class<UpdateLeadResult> getInputType() {
            return UpdateLeadResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateLeadResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
