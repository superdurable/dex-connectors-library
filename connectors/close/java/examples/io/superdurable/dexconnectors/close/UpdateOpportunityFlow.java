// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace the selected Close opportunity fields. */
public final class UpdateOpportunityFlow implements Flow<UpdateOpportunityInput> {
    private final MutationStep<
                    UpdateOpportunityInput,
                    UpdateOpportunityInput,
                    Opportunity,
                    UpdateOpportunityResult>
            replacement;
    private final ReturnOpportunity complete = new ReturnOpportunity();

    /** Bind the Close replacement when the Worker registers this Flow. */
    public UpdateOpportunityFlow(Mutation<UpdateOpportunityInput, Opportunity> operation) {
        replacement =
                new MutationStep<
                        UpdateOpportunityInput,
                        UpdateOpportunityInput,
                        Opportunity,
                        UpdateOpportunityResult>(
                        CloseSteps.newUpdateOpportunityStep(
                                        "UpdateOpportunity",
                                        UpdateOpportunityInput.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Replace the selected Close opportunity fields."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("updated", ReturnOpportunity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseUpdateOpportunity";
    }

    @Override
    public StepList<UpdateOpportunityInput> getSteps() {
        return StepList.startStep(replacement).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnOpportunity implements Step<UpdateOpportunityResult> {
        @Override
        public Class<UpdateOpportunityResult> getInputType() {
            return UpdateOpportunityResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateOpportunityResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
