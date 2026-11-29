// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** List topics from Resend. */
public final class ListTopicsFlow implements Flow<ListTopicsInput> {
    private final QueryStep<ListTopicsInput, ListTopicsInput, TopicPage, ListTopicsResult> query;
    private final ReturnTopicPage complete = new ReturnTopicPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public ListTopicsFlow(Query<ListTopicsInput, TopicPage> operation) {
        query =
                new QueryStep<ListTopicsInput, ListTopicsInput, TopicPage, ListTopicsResult>(
                        ResendQueries.newListTopicsStep(
                                        "ListTopics",
                                        ListTopicsInput.class,
                                        new StepAnnotations(
                                                "list-topics",
                                                "Resend topics",
                                                "List topics from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("listed", ReturnTopicPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendListTopics";
    }

    @Override
    public StepList<ListTopicsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-topics group-label:"Resend topics"
    // dex:explanation text:"Return the TopicPage result."
    public static final class ReturnTopicPage implements Step<ListTopicsResult> {
        @Override
        public Class<ListTopicsResult> getInputType() {
            return ListTopicsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListTopicsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
