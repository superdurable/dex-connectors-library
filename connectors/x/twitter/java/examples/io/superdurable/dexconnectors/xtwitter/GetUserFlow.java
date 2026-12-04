// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.xtwitter.GetUserFlow.GetUserRequest;
import io.superdurable.dexconnectors.xtwitter.XSteps.*;

/** Read a public X profile by username. */
public final class GetUserFlow implements Flow<GetUserRequest> {
    /** Form input for this X Flow. */
    public static final class GetUserRequest {
        /** Public handle without the leading @. */
        public String username;

        /** Create a request for Dex Web. */
        public GetUserRequest() {}

        /** Select the public X resource to read. */
        public GetUserRequest(String username) {
            this.username = username;
        }
    }

    private final QueryStep<GetUserRequest, GetUserInput, UserMetadata, GetUserResult> query;
    private final ReturnUserMetadata complete = new ReturnUserMetadata();

    /** Bind the X query when the Worker registers this Flow. */
    public GetUserFlow(Query<GetUserInput, UserMetadata> operation) {
        query =
                new QueryStep<GetUserRequest, GetUserInput, UserMetadata, GetUserResult>(
                        XSteps.newGetUserStep(
                                        "GetUser",
                                        GetUserRequest.class,
                                        new StepAnnotations(
                                                "x", "X", "Read a public X profile by username."),
                                        operation,
                                        new ConnectionRef("x-twitter", "x-twitter"),
                                        input -> new GetUserInput(input.username))
                                .branch("found", ReturnUserMetadata.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaXGetUser";
    }

    @Override
    public StepList<GetUserRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:x group-label:"X"
    // dex:explanation text:"Return the X result."
    public static final class ReturnUserMetadata implements Step<GetUserResult> {
        @Override
        public Class<GetUserResult> getInputType() {
            return GetUserResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetUserResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
