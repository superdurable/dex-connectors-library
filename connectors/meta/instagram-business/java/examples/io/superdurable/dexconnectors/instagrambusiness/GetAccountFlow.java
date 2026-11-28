// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.instagrambusiness.GetAccountFlow.GetAccountRequest;
import io.superdurable.dexconnectors.instagrambusiness.InstagramSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the public identity and media count of a professional account. */
public final class GetAccountFlow implements Flow<GetAccountRequest> {
    /** Form input for this InstagramBusiness Flow. */
    public static final class GetAccountRequest {
        /** Numeric Instagram identifier. */
        public String igUserId;

        /** Create a request for Dex Web. */
        public GetAccountRequest() {}

        /** Select the Instagram resource to read. */
        public GetAccountRequest(String igUserId) {
            this.igUserId = igUserId;
        }
    }

    private final QueryStep<GetAccountRequest, GetAccountInput, InstagramAccount, GetAccountResult>
            query;
    private final ReturnInstagramAccount complete = new ReturnInstagramAccount();

    /** Bind the InstagramBusiness query when the Worker registers this Flow. */
    public GetAccountFlow(Query<GetAccountInput, InstagramAccount> operation) {
        query =
                new QueryStep<
                        GetAccountRequest, GetAccountInput, InstagramAccount, GetAccountResult>(
                        InstagramSteps.newGetAccountStep(
                                        "GetAccount",
                                        GetAccountRequest.class,
                                        new StepAnnotations(
                                                "instagram",
                                                "Instagram Business",
                                                "Read the public identity and media count of a"
                                                    + " professional account."),
                                        operation,
                                        new ConnectionRef(
                                                "instagram-business", "instagram-business"),
                                        input -> new GetAccountInput(input.igUserId))
                                .branch("found", ReturnInstagramAccount.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaInstagramBusinessGetAccount";
    }

    @Override
    public StepList<GetAccountRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:instagram group-label:"Instagram Business"
    // dex:explanation text:"Return the InstagramBusiness result."
    public static final class ReturnInstagramAccount implements Step<GetAccountResult> {
        @Override
        public Class<GetAccountResult> getInputType() {
            return GetAccountResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetAccountResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
