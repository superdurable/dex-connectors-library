// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Close email. */
public final class CreateEmailFlow implements Flow<CreateEmailInput> {
    private final MutationStep<CreateEmailInput, CreateEmailInput, EmailActivity, CreateEmailResult>
            write;
    private final ReturnEmailActivity complete = new ReturnEmailActivity();

    /** Bind the Close write when the Worker registers this Flow. */
    public CreateEmailFlow(Mutation<CreateEmailInput, EmailActivity> operation) {
        write =
                new MutationStep<
                        CreateEmailInput, CreateEmailInput, EmailActivity, CreateEmailResult>(
                        CloseSteps.newCreateEmailStep(
                                        "CreateEmail",
                                        CreateEmailInput.class,
                                        new StepAnnotations(
                                                "close", "Close", "Create a Close email."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("created", ReturnEmailActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseCreateEmail";
    }

    @Override
    public StepList<CreateEmailInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnEmailActivity implements Step<CreateEmailResult> {
        @Override
        public Class<CreateEmailResult> getInputType() {
            return CreateEmailResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateEmailResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
