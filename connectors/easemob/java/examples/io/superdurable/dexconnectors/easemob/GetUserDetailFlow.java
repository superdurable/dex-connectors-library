// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easemob;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.easemob.UserLookup.GetUserDetailResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read Easemob getUserDetail once using the named project connection. */
public final class GetUserDetailFlow implements Flow<GetUserDetailFlow.Request> {
    /** Select an IM user in the connected Easemob application. */
    public static final class Request {
        /** Registered lowercase IM user ID. */
        public String userId;
    }

    private final QueryStep<Request, GetUserDetailInput, UserDetail, GetUserDetailResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public GetUserDetailFlow(Query<GetUserDetailInput, UserDetail> operation) {
        read =
                new QueryStep<Request, GetUserDetailInput, UserDetail, GetUserDetailResult>(
                        UserLookup.newGetUserDetailStep(
                                        "GetUserDetail",
                                        Request.class,
                                        new StepAnnotations(
                                                "easemob",
                                                "Easemob",
                                                "Read Easemob getUserDetail."),
                                        operation,
                                        new ConnectionRef("easemob", "easemob"),
                                        input -> new GetUserDetailInput(input.userId))
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaEasemobGetUserDetail";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:easemob group-label:"Easemob"
    // dex:explanation text:"Return the Easemob getUserDetail result."
    public static final class ReturnResult implements Step<GetUserDetailResult> {
        @Override
        public Class<GetUserDetailResult> getInputType() {
            return GetUserDetailResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetUserDetailResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
