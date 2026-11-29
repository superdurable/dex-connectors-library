// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xingyapi;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.xingyapi.XingyAPISteps.*;

/** Read the instance status. */
public final class GetInstanceOnlineStatusFlow implements Flow<GetInstanceOnlineStatusInput> {
    private final QueryStep<
                    GetInstanceOnlineStatusInput,
                    GetInstanceOnlineStatusInput,
                    GetInstanceOnlineStatusOutput,
                    GetInstanceOnlineStatusResult>
            query;
    private final ReturnStatus complete = new ReturnStatus();

    /** Bind the XingyAPI query when the Worker registers this Flow. */
    public GetInstanceOnlineStatusFlow(
            Query<GetInstanceOnlineStatusInput, GetInstanceOnlineStatusOutput> operation) {
        query =
                new QueryStep<
                        GetInstanceOnlineStatusInput,
                        GetInstanceOnlineStatusInput,
                        GetInstanceOnlineStatusOutput,
                        GetInstanceOnlineStatusResult>(
                        XingyAPISteps.newGetInstanceOnlineStatusStep(
                                        "GetInstanceOnlineStatus",
                                        GetInstanceOnlineStatusInput.class,
                                        new StepAnnotations(
                                                "instances",
                                                "Instances",
                                                "Read the instance status."),
                                        operation,
                                        new ConnectionRef("xingyapi", "xingyapi"),
                                        input -> input)
                                .branch("checked", ReturnStatus.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaXingyAPIGetInstanceOnlineStatus";
    }

    @Override
    public StepList<GetInstanceOnlineStatusInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:instances group-label:"Instances"
    // dex:explanation text:"Return the instance status."
    public static final class ReturnStatus implements Step<GetInstanceOnlineStatusResult> {
        @Override
        public Class<GetInstanceOnlineStatusResult> getInputType() {
            return GetInstanceOnlineStatusResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetInstanceOnlineStatusResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
