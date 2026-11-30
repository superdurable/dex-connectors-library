// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.webfeed.WebFeedSteps.*;

/** Read entries from a public feed. */
public final class ReadFeedFlow implements Flow<ReadFeedFlow.FeedRequest> {
    /** Start this query for a public feed URL. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder
    public static final class FeedRequest {
        /** Public HTTP or HTTPS address of the feed. */
        public String url;

        /** Maximum number of entries; zero uses the manifest default. */
        public int limit;
    }

    private final QueryStep<FeedRequest, ReadFeedInput, Feed, ReadFeedResult> query;
    private final ReturnFeed complete = new ReturnFeed();

    /** Bind the WebFeed query when the Worker registers this Flow. */
    public ReadFeedFlow(Query<ReadFeedInput, Feed> operation) {
        query =
                new QueryStep<FeedRequest, ReadFeedInput, Feed, ReadFeedResult>(
                        WebFeedSteps.newReadFeedStep(
                                        "ReadFeed",
                                        FeedRequest.class,
                                        new StepAnnotations(
                                                "web-feed-public",
                                                "WebFeed",
                                                "Read entries from a public feed."),
                                        operation,
                                        new ConnectionRef("web-feed", "web-feed-public"),
                                        input ->
                                                new ReadFeedInput(
                                                        input.url, "", "", input.limit, 0))
                                .branch("read", ReturnFeed.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaReadPublicFeed";
    }

    @Override
    public StepList<FeedRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:webfeed group-label:"WebFeed"
    // dex:explanation text:"Return the fetched feed entries."
    public static final class ReturnFeed implements Step<ReadFeedResult> {
        @Override
        public Class<ReadFeedResult> getInputType() {
            return ReadFeedResult.class;
        }

        @Override
        public StepDecision execute(Context context, ReadFeedResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
