// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meiqia;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.meiqia.MeiqiaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the conversation metadata. */
public final class GetConversationFlow implements Flow<GetConversationInput> {
    private final QueryStep<
                    GetConversationInput,
                    GetConversationInput,
                    GetConversationOutput,
                    GetConversationResult>
            query;
    private final ReturnConversation complete = new ReturnConversation();

    /** Bind the Meiqia query when the Worker registers this Flow. */
    public GetConversationFlow(Query<GetConversationInput, GetConversationOutput> operation) {
        query =
                new QueryStep<
                        GetConversationInput,
                        GetConversationInput,
                        GetConversationOutput,
                        GetConversationResult>(
                        MeiqiaSteps.newGetConversationStep(
                                        "GetConversation",
                                        GetConversationInput.class,
                                        new StepAnnotations(
                                                "conversations",
                                                "Conversations",
                                                "Read the conversation metadata."),
                                        operation,
                                        new ConnectionRef("meiqia", "meiqia"),
                                        input -> input)
                                .branch("found", ReturnConversation.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaMeiqiaGetConversation";
    }

    @Override
    public StepList<GetConversationInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:conversations group-label:"Conversations"
    // dex:explanation text:"Return the conversation metadata."
    public static final class ReturnConversation implements Step<GetConversationResult> {
        @Override
        public Class<GetConversationResult> getInputType() {
            return GetConversationResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetConversationResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
