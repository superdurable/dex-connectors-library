// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateModels.*;
import io.superdurable.dexconnectors.resend.ResourceUpdateSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Update contact topics in Resend. */
public final class UpdateContactTopicsFlow implements Flow<UpdateContactTopicsInput> {
    private final MutationStep<
                    UpdateContactTopicsInput,
                    UpdateContactTopicsInput,
                    UpdatedContactTopics,
                    UpdateContactTopicsResult>
            action;
    private final ReturnUpdatedContactTopics complete = new ReturnUpdatedContactTopics();

    /** Bind the Resend action when the Worker registers this Flow. */
    public UpdateContactTopicsFlow(
            Mutation<UpdateContactTopicsInput, UpdatedContactTopics> operation) {
        action =
                new MutationStep<
                        UpdateContactTopicsInput,
                        UpdateContactTopicsInput,
                        UpdatedContactTopics,
                        UpdateContactTopicsResult>(
                        ResourceUpdateSteps.newUpdateContactTopicsStep(
                                        "UpdateContactTopics",
                                        UpdateContactTopicsInput.class,
                                        new StepAnnotations(
                                                "update-contact-topics",
                                                "Resend",
                                                "Update contact topics in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("updated", ReturnUpdatedContactTopics.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendUpdateContactTopics";
    }

    @Override
    public StepList<UpdateContactTopicsInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:update-contact-topics group-label:"Resend"
    // dex:explanation text:"Return the UpdatedContactTopics result."
    public static final class ReturnUpdatedContactTopics
            implements Step<UpdateContactTopicsResult> {
        @Override
        public Class<UpdateContactTopicsResult> getInputType() {
            return UpdateContactTopicsResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateContactTopicsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
