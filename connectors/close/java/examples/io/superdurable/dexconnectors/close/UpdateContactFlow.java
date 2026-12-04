// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace the selected Close contact fields. */
public final class UpdateContactFlow implements Flow<UpdateContactInput> {
    private final MutationStep<UpdateContactInput, UpdateContactInput, Contact, UpdateContactResult>
            replacement;
    private final ReturnContact complete = new ReturnContact();

    /** Bind the Close replacement when the Worker registers this Flow. */
    public UpdateContactFlow(Mutation<UpdateContactInput, Contact> operation) {
        replacement =
                new MutationStep<
                        UpdateContactInput, UpdateContactInput, Contact, UpdateContactResult>(
                        CloseSteps.newUpdateContactStep(
                                        "UpdateContact",
                                        UpdateContactInput.class,
                                        new StepAnnotations(
                                                "close",
                                                "Close",
                                                "Replace the selected Close contact fields."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("updated", ReturnContact.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseUpdateContact";
    }

    @Override
    public StepList<UpdateContactInput> getSteps() {
        return StepList.startStep(replacement).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnContact implements Step<UpdateContactResult> {
        @Override
        public Class<UpdateContactResult> getInputType() {
            return UpdateContactResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateContactResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
