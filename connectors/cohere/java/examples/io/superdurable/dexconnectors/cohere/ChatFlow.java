// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.cohere.CohereSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Generate a text reply to the conversation. */
public final class ChatFlow implements Flow<ChatInput> {
    private final QueryStep<ChatInput, ChatInput, ChatOutput, ChatResult> query;
    private final ReturnChatOutput complete = new ReturnChatOutput();

    /** Bind the Cohere query when the Worker registers this Flow. */
    public ChatFlow(Query<ChatInput, ChatOutput> operation) {
        query =
                new QueryStep<ChatInput, ChatInput, ChatOutput, ChatResult>(
                        CohereSteps.newChatStep(
                                        "Chat",
                                        ChatInput.class,
                                        new StepAnnotations(
                                                "cohere",
                                                "Cohere",
                                                "Generate a text reply to the conversation."),
                                        operation,
                                        new ConnectionRef("cohere", "cohere"),
                                        input -> input)
                                .branch("answered", ReturnChatOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCohereChat";
    }

    @Override
    public StepList<ChatInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:cohere group-label:"Cohere"
    // dex:explanation text:"Return the chat result."
    public static final class ReturnChatOutput implements Step<ChatResult> {
        @Override
        public Class<ChatResult> getInputType() {
            return ChatResult.class;
        }

        @Override
        public StepDecision execute(Context context, ChatResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
