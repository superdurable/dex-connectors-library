// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netease;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.netease.UserProfile.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the user profile Flow with the static netease connection. */
public final class UserProfileWorker {
    private UserProfileWorker() {}

    /** Start a Worker with project credentials supplied through its process environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        UserProfile.Credentials account =
                new UserProfile.Credentials(
                        new SecretString(
                                java.util.Objects.requireNonNull(
                                        System.getenv("NETEASE_APP_KEY"),
                                        "NETEASE_APP_KEY is required")),
                        new SecretString(
                                java.util.Objects.requireNonNull(
                                        System.getenv("NETEASE_APP_SECRET"),
                                        "NETEASE_APP_SECRET is required")));
        UserProfileFlow flow = new UserProfileFlow(new GetUserProfileOperation(call -> account));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("user-profile-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** Start a profile lookup with the IM account ID assigned at registration. */
    public static final class ProfileRequest {
        /** IM account ID whose public profile the Flow should return. */
        public final String accountId;

        /** Select the account to read. */
        @com.fasterxml.jackson.annotation.JsonCreator
        public ProfileRequest(
                @com.fasterxml.jackson.annotation.JsonProperty("accountId") String accountId) {
            this.accountId = accountId;
        }
    }

    /** Read the user profile and return the public identity. */
    public static final class UserProfileFlow implements Flow<ProfileRequest> {
        private final QueryStep<
                        ProfileRequest,
                        GetUserProfileInput,
                        GetUserProfileOutput,
                        GetUserProfileResult>
                query;
        private final ReturnUser complete = new ReturnUser();

        /** Bind the operation during Worker registration. */
        public UserProfileFlow(GetUserProfileOperation operation) {
            query =
                    new QueryStep<
                            ProfileRequest,
                            GetUserProfileInput,
                            GetUserProfileOutput,
                            GetUserProfileResult>(
                            UserProfile.newGetUserProfileStep(
                                            "GetUserProfile",
                                            ProfileRequest.class,
                                            new StepAnnotations(
                                                    "user-profile",
                                                    "User profile",
                                                    "Read the user profile for the configured"
                                                            + " connection."),
                                            operation,
                                            new ConnectionRef("netease", "netease"),
                                            input -> new GetUserProfileInput(input.accountId))
                                    .branch("fetched", ReturnUser.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaNetEaseUserProfile";
        }

        @Override
        public StepList<ProfileRequest> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:user-profile group-label:"User profile"
    // dex:explanation text:"Complete with the provider's user profile."
    public static final class ReturnUser implements Step<GetUserProfileResult> {
        @Override
        public Class<GetUserProfileResult> getInputType() {
            return GetUserProfileResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetUserProfileResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
