// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one topic from Resend. */
public final class GetTopicFlow implements Flow<GetTopicInput> {
    private final QueryStep<GetTopicInput, GetTopicInput, Topic, GetTopicResult> query;
    private final ReturnTopic complete = new ReturnTopic();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetTopicFlow(Query<GetTopicInput, Topic> operation) {
        query =
                new QueryStep<GetTopicInput, GetTopicInput, Topic, GetTopicResult>(
                        ResendQueries.newGetTopicStep(
                                        "GetTopic",
                                        GetTopicInput.class,
                                        new StepAnnotations(
                                                "get-topic",
                                                "Resend topics",
                                                "Read one topic from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnTopic.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetTopic";
    }

    @Override
    public StepList<GetTopicInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-topic group-label:"Resend topics"
    // dex:explanation text:"Return the Topic result."
    public static final class ReturnTopic implements Step<GetTopicResult> {
        @Override
        public Class<GetTopicResult> getInputType() {
            return GetTopicResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTopicResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
