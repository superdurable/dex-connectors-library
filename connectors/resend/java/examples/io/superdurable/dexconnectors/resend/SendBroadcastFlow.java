// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResourceActionModels.BroadcastReference;
import io.superdurable.dexconnectors.resend.ResourceCreationModels.SendBroadcastInput;
import io.superdurable.dexconnectors.resend.ResourceCreationSteps.SendBroadcastResult;
import io.superdurable.dexconnectors.sdk.*;

/** Send broadcast in Resend. */
public final class SendBroadcastFlow implements Flow<SendBroadcastInput> {
    private final MutationStep<
                    SendBroadcastInput, SendBroadcastInput, BroadcastReference, SendBroadcastResult>
            action;
    private final ReturnBroadcastReference complete = new ReturnBroadcastReference();

    /** Bind the Resend action when the Worker registers this Flow. */
    public SendBroadcastFlow(Mutation<SendBroadcastInput, BroadcastReference> operation) {
        action =
                new MutationStep<
                        SendBroadcastInput,
                        SendBroadcastInput,
                        BroadcastReference,
                        SendBroadcastResult>(
                        ResourceCreationSteps.newSendBroadcastStep(
                                        "SendBroadcast",
                                        SendBroadcastInput.class,
                                        new StepAnnotations(
                                                "send-broadcast",
                                                "Resend",
                                                "Send broadcast in Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("sent", ReturnBroadcastReference.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendSendBroadcast";
    }

    @Override
    public StepList<SendBroadcastInput> getSteps() {
        return StepList.startStep(action).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:send-broadcast group-label:"Resend"
    // dex:explanation text:"Return the BroadcastReference result."
    public static final class ReturnBroadcastReference implements Step<SendBroadcastResult> {
        @Override
        public Class<SendBroadcastResult> getInputType() {
            return SendBroadcastResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendBroadcastResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
