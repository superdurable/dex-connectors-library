// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.trello.TrelloSteps.UpdateCardResult;

/** Update a Trello card and read it back. */
public final class UpdateCardFlow implements Flow<UpdateCardInput> {
    private final MutationStep<UpdateCardInput, UpdateCardInput, UpdateCardOutput, UpdateCardResult>
            write;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public UpdateCardFlow(Mutation<UpdateCardInput, UpdateCardOutput> operation) {
        write =
                new MutationStep<
                        UpdateCardInput, UpdateCardInput, UpdateCardOutput, UpdateCardResult>(
                        TrelloSteps.newUpdateCardStep(
                                        "UpdateCard",
                                        UpdateCardInput.class,
                                        new StepAnnotations(
                                                "trello",
                                                "Trello",
                                                "Update a Trello card and read it back."),
                                        operation,
                                        new ConnectionRef("trello", "trello"),
                                        input -> input)
                                .branch("updated", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTrelloUpdateCard";
    }

    @Override
    public StepList<UpdateCardInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:trello group-label:"Trello"
    // dex:explanation text:"Return the Trello updateCard result."
    public static final class ReturnResult implements Step<UpdateCardResult> {
        @Override
        public Class<UpdateCardResult> getInputType() {
            return UpdateCardResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateCardResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
