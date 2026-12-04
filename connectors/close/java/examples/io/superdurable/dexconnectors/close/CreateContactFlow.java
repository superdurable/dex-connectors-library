// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Close contact. */
public final class CreateContactFlow implements Flow<CreateContactInput> {
    private final MutationStep<CreateContactInput, CreateContactInput, Contact, CreateContactResult>
            write;
    private final ReturnContact complete = new ReturnContact();

    /** Bind the Close write when the Worker registers this Flow. */
    public CreateContactFlow(Mutation<CreateContactInput, Contact> operation) {
        write =
                new MutationStep<
                        CreateContactInput, CreateContactInput, Contact, CreateContactResult>(
                        CloseSteps.newCreateContactStep(
                                        "CreateContact",
                                        CreateContactInput.class,
                                        new StepAnnotations(
                                                "close", "Close", "Create a Close contact."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("created", ReturnContact.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseCreateContact";
    }

    @Override
    public StepList<CreateContactInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnContact implements Step<CreateContactResult> {
        @Override
        public Class<CreateContactResult> getInputType() {
            return CreateContactResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateContactResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
