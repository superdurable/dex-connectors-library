// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.trello.TrelloSteps.CreateCardResult;

/** Create a card in the selected Trello list. */
public final class CreateCardFlow implements Flow<CreateCardInput> {
    private final MutationStep<CreateCardInput, CreateCardInput, CreateCardOutput, CreateCardResult>
            write;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public CreateCardFlow(Mutation<CreateCardInput, CreateCardOutput> operation) {
        write =
                new MutationStep<
                        CreateCardInput, CreateCardInput, CreateCardOutput, CreateCardResult>(
                        TrelloSteps.newCreateCardStep(
                                        "CreateCard",
                                        CreateCardInput.class,
                                        new StepAnnotations(
                                                "trello",
                                                "Trello",
                                                "Create a card in the selected Trello list."),
                                        operation,
                                        new ConnectionRef("trello", "trello"),
                                        input -> input)
                                .branch("created", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTrelloCreateCard";
    }

    @Override
    public StepList<CreateCardInput> getSteps() {
        return StepList.startStep(write).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:trello group-label:"Trello"
    // dex:explanation text:"Return the Trello createCard result."
    public static final class ReturnResult implements Step<CreateCardResult> {
        @Override
        public Class<CreateCardResult> getInputType() {
            return CreateCardResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateCardResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
