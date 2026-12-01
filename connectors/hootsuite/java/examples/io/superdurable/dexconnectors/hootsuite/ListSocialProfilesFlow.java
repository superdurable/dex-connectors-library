// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.databind.annotation.JsonSerialize;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.hootsuite.HootsuiteSteps.ListSocialProfilesResult;
import io.superdurable.dexconnectors.hootsuite.ListSocialProfilesFlow.Request;
import io.superdurable.dexconnectors.sdk.*;

/** Read the visible Hootsuite publishing profiles. */
public final class ListSocialProfilesFlow implements Flow<Request> {
    /** Empty input for the connected user's publishing profiles. */
    @JsonSerialize
    public static final class Request {}

    private final QueryStep<
                    Request, ListSocialProfilesInput, SocialProfilesPage, ListSocialProfilesResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListSocialProfilesFlow(Query<ListSocialProfilesInput, SocialProfilesPage> operation) {
        read =
                new QueryStep<
                        Request,
                        ListSocialProfilesInput,
                        SocialProfilesPage,
                        ListSocialProfilesResult>(
                        HootsuiteSteps.newListSocialProfilesStep(
                                        "ListSocialProfiles",
                                        Request.class,
                                        new StepAnnotations(
                                                "hootsuite",
                                                "Hootsuite",
                                                "Read the visible Hootsuite publishing profiles."),
                                        operation,
                                        new ConnectionRef("hootsuite", "hootsuite"),
                                        input -> new ListSocialProfilesInput())
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHootsuiteListSocialProfiles";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:hootsuite group-label:"Hootsuite"
    // dex:explanation text:"Return the Hootsuite listSocialProfiles result."
    public static final class ReturnResult implements Step<ListSocialProfilesResult> {
        @Override
        public Class<ListSocialProfilesResult> getInputType() {
            return ListSocialProfilesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListSocialProfilesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
