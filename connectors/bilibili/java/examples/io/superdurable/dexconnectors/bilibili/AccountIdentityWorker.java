// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bilibili;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.bilibili.AccountIdentity.*;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the authorized user Flow with the static bilibili connection. */
public final class AccountIdentityWorker {
    private AccountIdentityWorker() {}

    /** Start a Worker with project credentials supplied through its process environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AccountIdentity.Credentials account =
                new AccountIdentity.Credentials(
                        System.getenv("BILIBILI_CLIENT_ID"),
                        new SecretString(
                                java.util.Objects.requireNonNull(
                                        System.getenv("BILIBILI_APP_SECRET"),
                                        "BILIBILI_APP_SECRET is required")),
                        new SecretString(
                                java.util.Objects.requireNonNull(
                                        System.getenv("BILIBILI_ACCESS_TOKEN"),
                                        "BILIBILI_ACCESS_TOKEN is required")));
        AccountIdentityFlow flow =
                new AccountIdentityFlow(new GetAuthorizedUserOperation(call -> account));
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("account-identity-blobs")
                                                .toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    /** Empty Flow input for reading the configured connection's authorized user. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder({})
    public static final class AccountIdentityRequest {}

    /** Read the authorized user and return the public identity. */
    public static final class AccountIdentityFlow implements Flow<AccountIdentityRequest> {
        private final QueryStep<
                        AccountIdentityRequest,
                        GetAuthorizedUserInput,
                        AuthorizedUser,
                        GetAuthorizedUserResult>
                query;
        private final ReturnUser complete = new ReturnUser();

        /** Bind the operation during Worker registration. */
        public AccountIdentityFlow(GetAuthorizedUserOperation operation) {
            query =
                    new QueryStep<
                            AccountIdentityRequest,
                            GetAuthorizedUserInput,
                            AuthorizedUser,
                            GetAuthorizedUserResult>(
                            AccountIdentity.newGetAuthorizedUserStep(
                                            "GetAuthorizedUser",
                                            AccountIdentityRequest.class,
                                            new StepAnnotations(
                                                    "account-identity",
                                                    "Authorized user",
                                                    "Read the authorized user for the configured"
                                                            + " connection."),
                                            operation,
                                            new ConnectionRef("bilibili", "bilibili"),
                                            ignored -> new GetAuthorizedUserInput())
                                    .branch("found", ReturnUser.class)
                                    .build()) {};
        }

        @Override
        public String getFlowType() {
            return "JavaBilibiliAccountIdentity";
        }

        @Override
        public StepList<AccountIdentityRequest> getSteps() {
            return StepList.startStep(query).otherSteps(complete);
        }

        @Override
        public PersistenceSchema getPersistenceSchema() {
            return PersistenceSchema.of();
        }
    }

    // dex:group group-id:account-identity group-label:"Authorized user"
    // dex:explanation text:"Complete with the provider's authorized user."
    public static final class ReturnUser implements Step<GetAuthorizedUserResult> {
        @Override
        public Class<GetAuthorizedUserResult> getInputType() {
            return GetAuthorizedUserResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetAuthorizedUserResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
