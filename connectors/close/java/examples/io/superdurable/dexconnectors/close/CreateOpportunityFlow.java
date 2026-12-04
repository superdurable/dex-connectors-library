// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Close opportunity. */
public final class CreateOpportunityFlow implements Flow<CreateOpportunityInput> {
    private final MutationStep<
                    CreateOpportunityInput,
                    CreateOpportunityInput,
                    Opportunity,
                    CreateOpportunityResult>
            write;
    private final ReturnOpportunity complete = new ReturnOpportunity();

    /** Bind the Close write when the Worker registers this Flow. */
    public CreateOpportunityFlow(Mutation<CreateOpportunityInput, Opportunity> operation) {
        write =
                new MutationStep<
                        CreateOpportunityInput,
                        CreateOpportunityInput,
                        Opportunity,
                        CreateOpportunityResult>(
                        CloseSteps.newCreateOpportunityStep(
                                        "CreateOpportunity",
                                        CreateOpportunityInput.class,
                                        new StepAnnotations(
                                                "close", "Close", "Create a Close opportunity."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("created", ReturnOpportunity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseCreateOpportunity";
    }

    @Override
    public StepList<CreateOpportunityInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnOpportunity implements Step<CreateOpportunityResult> {
        @Override
        public Class<CreateOpportunityResult> getInputType() {
            return CreateOpportunityResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateOpportunityResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
