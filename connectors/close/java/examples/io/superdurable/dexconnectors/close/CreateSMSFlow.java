// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.close.CloseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Close sms. */
public final class CreateSMSFlow implements Flow<CreateSMSInput> {
    private final MutationStep<CreateSMSInput, CreateSMSInput, SMSActivity, CreateSMSResult> write;
    private final ReturnSMSActivity complete = new ReturnSMSActivity();

    /** Bind the Close write when the Worker registers this Flow. */
    public CreateSMSFlow(Mutation<CreateSMSInput, SMSActivity> operation) {
        write =
                new MutationStep<CreateSMSInput, CreateSMSInput, SMSActivity, CreateSMSResult>(
                        CloseSteps.newCreateSMSStep(
                                        "CreateSMS",
                                        CreateSMSInput.class,
                                        new StepAnnotations(
                                                "close", "Close", "Create a Close sms."),
                                        operation,
                                        new ConnectionRef("close", "close"),
                                        input -> input)
                                .branch("created", ReturnSMSActivity.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCloseCreateSMS";
    }

    @Override
    public StepList<CreateSMSInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:close group-label:"Close"
    // dex:explanation text:"Return the selected Close result."
    public static final class ReturnSMSActivity implements Step<CreateSMSResult> {
        @Override
        public Class<CreateSMSResult> getInputType() {
            return CreateSMSResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateSMSResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
