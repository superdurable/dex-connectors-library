// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.xtwitter.SearchRecentPostsFlow.SearchRecentPostsRequest;
import io.superdurable.dexconnectors.xtwitter.XSteps.*;

/** Search one page of recent public Posts. */
public final class SearchRecentPostsFlow implements Flow<SearchRecentPostsRequest> {
    /** Form input for this X Flow. */
    public static final class SearchRecentPostsRequest {
        /** X search expression. */
        public String query;

        /** Cursor returned by the preceding page. Empty selects the first page. */
        public String nextToken = "";

        /** Page size, from 10 to 100; zero uses the default. */
        public long maxResults;

        /** Create a request for Dex Web. */
        public SearchRecentPostsRequest() {}

        /** Select the public X resource to read. */
        public SearchRecentPostsRequest(String query, long maxResults, String nextToken) {
            this.query = query;
            this.maxResults = maxResults;
            this.nextToken = nextToken;
        }
    }

    private final QueryStep<
                    SearchRecentPostsRequest,
                    SearchRecentPostsInput,
                    PostPage,
                    SearchRecentPostsResult>
            query;
    private final ReturnPostPage complete = new ReturnPostPage();

    /** Bind the X query when the Worker registers this Flow. */
    public SearchRecentPostsFlow(Query<SearchRecentPostsInput, PostPage> operation) {
        query =
                new QueryStep<
                        SearchRecentPostsRequest,
                        SearchRecentPostsInput,
                        PostPage,
                        SearchRecentPostsResult>(
                        XSteps.newSearchRecentPostsStep(
                                        "SearchRecentPosts",
                                        SearchRecentPostsRequest.class,
                                        new StepAnnotations(
                                                "x",
                                                "X",
                                                "Search one page of recent public Posts."),
                                        operation,
                                        new ConnectionRef("x-twitter", "x-twitter"),
                                        input ->
                                                new SearchRecentPostsInput(
                                                        input.query,
                                                        input.maxResults,
                                                        input.nextToken))
                                .branch("found", ReturnPostPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaXSearchRecentPosts";
    }

    @Override
    public StepList<SearchRecentPostsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:x group-label:"X"
    // dex:explanation text:"Return the X result."
    public static final class ReturnPostPage implements Step<SearchRecentPostsResult> {
        @Override
        public Class<SearchRecentPostsResult> getInputType() {
            return SearchRecentPostsResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchRecentPostsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
