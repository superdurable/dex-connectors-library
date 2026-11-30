// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.plaid.PlaidSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Disconnect the linked Item and invalidate its access token. */
public final class RemoveItemFlow implements Flow<RemoveItemInput> {
    private final MutationStep<RemoveItemInput, RemoveItemInput, ItemRemoval, RemoveItemResult>
            removal;
    private final ReturnItemRemoval complete = new ReturnItemRemoval();

    /** Bind the Plaid removal when the Worker registers this Flow. */
    public RemoveItemFlow(Mutation<RemoveItemInput, ItemRemoval> operation) {
        removal =
                new MutationStep<RemoveItemInput, RemoveItemInput, ItemRemoval, RemoveItemResult>(
                        PlaidSteps.newRemoveItemStep(
                                        "RemoveItem",
                                        RemoveItemInput.class,
                                        new StepAnnotations(
                                                "plaid",
                                                "Plaid",
                                                "Disconnect the linked Item and invalidate its"
                                                        + " access token."),
                                        operation,
                                        new ConnectionRef("plaid", "plaid"),
                                        input -> input)
                                .branch("removed", ReturnItemRemoval.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPlaidRemoveItem";
    }

    @Override
    public StepList<RemoveItemInput> getSteps() {
        return StepList.startStep(removal).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:plaid group-label:"Plaid"
    // dex:explanation text:"Return the selected Plaid result."
    public static final class ReturnItemRemoval implements Step<RemoveItemResult> {
        @Override
        public Class<RemoveItemResult> getInputType() {
            return RemoveItemResult.class;
        }

        @Override
        public StepDecision execute(Context context, RemoveItemResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
