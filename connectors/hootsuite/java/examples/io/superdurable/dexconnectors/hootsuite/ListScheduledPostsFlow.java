// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.hootsuite.HootsuiteSteps.ListScheduledPostsResult;
import io.superdurable.dexconnectors.hootsuite.ListScheduledPostsFlow.Request;
import io.superdurable.dexconnectors.sdk.*;

/** Read a page of scheduled Hootsuite posts. */
public final class ListScheduledPostsFlow implements Flow<Request> {
    /** Input for this Hootsuite query. */
    public static final class Request {
        /** Inclusive RFC 3339 UTC start time with a Z suffix. */
        public String startTime;

        /** Exclusive RFC 3339 UTC end time, at most 28 days after the start. */
        public String endTime;

        /** Optional Hootsuite profile ID. */
        public String socialProfileId;

        /** Opaque continuation cursor, or blank for the first page. */
        public String cursor;
    }

    private final QueryStep<
                    Request, ListScheduledPostsInput, ScheduledPostsPage, ListScheduledPostsResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListScheduledPostsFlow(Query<ListScheduledPostsInput, ScheduledPostsPage> operation) {
        read =
                new QueryStep<
                        Request,
                        ListScheduledPostsInput,
                        ScheduledPostsPage,
                        ListScheduledPostsResult>(
                        HootsuiteSteps.newListScheduledPostsStep(
                                        "ListScheduledPosts",
                                        Request.class,
                                        new StepAnnotations(
                                                "hootsuite",
                                                "Hootsuite",
                                                "Read a page of scheduled Hootsuite posts."),
                                        operation,
                                        new ConnectionRef("hootsuite", "hootsuite"),
                                        input ->
                                                new ListScheduledPostsInput(
                                                        input.startTime,
                                                        input.endTime,
                                                        input.socialProfileId,
                                                        input.cursor))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHootsuiteListScheduledPosts";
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
    // dex:explanation text:"Return the Hootsuite listScheduledPosts result."
    public static final class ReturnResult implements Step<ListScheduledPostsResult> {
        @Override
        public Class<ListScheduledPostsResult> getInputType() {
            return ListScheduledPostsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListScheduledPostsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
