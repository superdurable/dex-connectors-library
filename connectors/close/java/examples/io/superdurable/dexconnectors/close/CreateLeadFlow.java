// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Close lead. */
public final class CreateLeadFlow implements Flow<CreateLeadInput> {
    private final MutationStep<CreateLeadInput, CreateLeadInput, Lead, CreateLeadResult> write;
    private final ReturnLead complete = new ReturnLead();

    /** Bind the Close write when the Worker registers this Flow. */
    public CreateLeadFlow(Mutation<CreateLeadInput, Lead> operation) {
        write =
                new MutationStep<CreateLeadInput, CreateLeadInput, Lead, CreateLeadResult>(
                        CloseSteps.newCreateLeadStep(
                                        "CreateLead",
                                        CreateLeadInput.class,
                                        new StepAnnotations(
                                                "close", "Close", "Create a Close lead."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("created", ReturnLead.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseCreateLead";
    }

    @Override
    public StepList<CreateLeadInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnLead implements Step<CreateLeadResult> {
        @Override
        public Class<CreateLeadResult> getInputType() {
            return CreateLeadResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateLeadResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
