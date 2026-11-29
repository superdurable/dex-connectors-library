// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.resend.ResendModels.*;
import io.superdurable.dexconnectors.resend.ResendQueries.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one broadcast from Resend. */
public final class GetBroadcastFlow implements Flow<GetBroadcastInput> {
    private final QueryStep<GetBroadcastInput, GetBroadcastInput, Broadcast, GetBroadcastResult>
            query;
    private final ReturnBroadcast complete = new ReturnBroadcast();

    /** Bind the Resend query when the Worker registers this Flow. */
    public GetBroadcastFlow(Query<GetBroadcastInput, Broadcast> operation) {
        query =
                new QueryStep<GetBroadcastInput, GetBroadcastInput, Broadcast, GetBroadcastResult>(
                        ResendQueries.newGetBroadcastStep(
                                        "GetBroadcast",
                                        GetBroadcastInput.class,
                                        new StepAnnotations(
                                                "get-broadcast",
                                                "Resend broadcasts",
                                                "Read one broadcast from Resend."),
                                        operation,
                                        new ConnectionRef("resend", "resend"),
                                        input -> input)
                                .branch("found", ReturnBroadcast.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaResendGetBroadcast";
    }

    @Override
    public StepList<GetBroadcastInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-broadcast group-label:"Resend broadcasts"
    // dex:explanation text:"Return the Broadcast result."
    public static final class ReturnBroadcast implements Step<GetBroadcastResult> {
        @Override
        public Class<GetBroadcastResult> getInputType() {
            return GetBroadcastResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetBroadcastResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
