// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ContactsModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Get contact topics from Resend. */
public final class GetContactTopicsFlow implements Flow<GetContactTopicsInput> {
    private final QueryStep<
                    GetContactTopicsInput,
                    GetContactTopicsInput,
                    ContactTopicPage,
                    GetContactTopicsResult>
            query;
    private final ReturnContactTopicPage complete = new ReturnContactTopicPage();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetContactTopicsFlow(Query<GetContactTopicsInput, ContactTopicPage> operation) {
        query =
                new QueryStep<
                        GetContactTopicsInput,
                        GetContactTopicsInput,
                        ContactTopicPage,
                        GetContactTopicsResult>(
                        ResendQueries.newGetContactTopicsStep(
                                        "GetContactTopics",
                                        GetContactTopicsInput.class,
                                        new StepAnnotations(
                                                "get-contact-topics",
                                                "Resend contacts",
                                                "Get contact topics from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnContactTopicPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetContactTopics";
    }

    @Override
    public StepList<GetContactTopicsInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-contact-topics group-label:"Resend contacts"
    // dex:explanation text:"Return the ContactTopicPage result."
    public static final class ReturnContactTopicPage implements Step<GetContactTopicsResult> {
        @Override
        public Class<GetContactTopicsResult> getInputType() {
            return GetContactTopicsResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetContactTopicsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
