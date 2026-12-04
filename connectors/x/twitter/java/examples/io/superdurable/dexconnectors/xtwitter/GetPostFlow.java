// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.xtwitter.GetPostFlow.GetPostRequest;
import io.superdurable.dexconnectors.xtwitter.XSteps.*;

/** Read a public X Post by ID. */
public final class GetPostFlow implements Flow<GetPostRequest> {
    /** Form input for this X Flow. */
    public static final class GetPostRequest {
        /** Decimal ID from the public Post URL. */
        public String postId;

        /** Create a request for Dex Web. */
        public GetPostRequest() {}

        /** Select the public X resource to read. */
        public GetPostRequest(String postId) {
            this.postId = postId;
        }
    }

    private final QueryStep<GetPostRequest, GetPostInput, PostMetadata, GetPostResult> query;
    private final ReturnPostMetadata complete = new ReturnPostMetadata();

    /** Bind the X query when the Worker registers this Flow. */
    public GetPostFlow(Query<GetPostInput, PostMetadata> operation) {
        query =
                new QueryStep<GetPostRequest, GetPostInput, PostMetadata, GetPostResult>(
                        XSteps.newGetPostStep(
                                        "GetPost",
                                        GetPostRequest.class,
                                        new StepAnnotations(
                                                "x", "X", "Read a public X Post by ID."),
                                        operation,
                                        new ConnectionRef("x-twitter", "x-twitter"),
                                        input -> new GetPostInput(input.postId))
                                .branch("found", ReturnPostMetadata.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaXGetPost";
    }

    @Override
    public StepList<GetPostRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:x group-label:"X"
    // dex:explanation text:"Return the X result."
    public static final class ReturnPostMetadata implements Step<GetPostResult> {
        @Override
        public Class<GetPostResult> getInputType() {
            return GetPostResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetPostResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
