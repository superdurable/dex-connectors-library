// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rongcloud;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.rongcloud.RongCloudSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the online status. */
public final class CheckUserOnlineFlow implements Flow<CheckUserOnlineInput> {
    private final QueryStep<
                    CheckUserOnlineInput,
                    CheckUserOnlineInput,
                    CheckUserOnlineOutput,
                    CheckUserOnlineResult>
            query;
    private final ReturnStatus complete = new ReturnStatus();

    /** Bind the RongCloud query when the Worker registers this Flow. */
    public CheckUserOnlineFlow(Query<CheckUserOnlineInput, CheckUserOnlineOutput> operation) {
        query =
                new QueryStep<
                        CheckUserOnlineInput,
                        CheckUserOnlineInput,
                        CheckUserOnlineOutput,
                        CheckUserOnlineResult>(
                        RongCloudSteps.newCheckUserOnlineStep(
                                        "CheckUserOnline",
                                        CheckUserOnlineInput.class,
                                        new StepAnnotations(
                                                "presence", "Presence", "Read the online status."),
                                        operation,
                                        new ConnectionRef("rongcloud", "rongcloud"),
                                        input -> input)
                                .branch("checked", ReturnStatus.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaRongCloudCheckUserOnline";
    }

    @Override
    public StepList<CheckUserOnlineInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:presence group-label:"Presence"
    // dex:explanation text:"Return the online status."
    public static final class ReturnStatus implements Step<CheckUserOnlineResult> {
        @Override
        public Class<CheckUserOnlineResult> getInputType() {
            return CheckUserOnlineResult.class;
        }

        @Override
        public StepDecision execute(Context context, CheckUserOnlineResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
