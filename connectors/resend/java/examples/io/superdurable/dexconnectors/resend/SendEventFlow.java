// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.LimitedWriteModels.*;
import io.superdurable.dexconnectors.resend.LimitedWriteSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Send event in Resend. */
public final class SendEventFlow implements Flow<SendEventInput> {
    private final MutationStep<SendEventInput, SendEventInput, EventSendReference, SendEventResult>
            action;
    private final ReturnEventSendReference complete = new ReturnEventSendReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public SendEventFlow(Mutation<SendEventInput, EventSendReference> operation) {
        action =
                new MutationStep<
                        SendEventInput, SendEventInput, EventSendReference, SendEventResult>(
                        LimitedWriteSteps.newSendEventStep(
                                        "SendEvent",
                                        SendEventInput.class,
                                        new StepAnnotations(
                                                "send-event", "Resend", "Send event in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("sent", ReturnEventSendReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendSendEvent";
    }

    @Override
    public StepList<SendEventInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:send-event group-label:"Resend"
    // dex:explanation text:"Return the EventSendReference result."
    public static final class ReturnEventSendReference implements Step<SendEventResult> {
        @Override
        public Class<SendEventResult> getInputType() {
            return SendEventResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendEventResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
