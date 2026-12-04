// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.honor;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.honor.HonorSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the owned app ID. */
public final class LookupAppIDFlow implements Flow<LookupAppIDFlow.PackageRequest> {
    /** Package selection entered when starting the example. */
    public static final class PackageRequest {
        /** Android package name of the owned app. */
        public String packageName;
    }

    private final QueryStep<PackageRequest, LookupAppIDInput, LookupAppIDOutput, LookupAppIDResult>
            query;
    private final ReturnAppID complete = new ReturnAppID();

    /** Bind the Honor query when the Worker registers this Flow. */
    public LookupAppIDFlow(Query<LookupAppIDInput, LookupAppIDOutput> operation) {
        query =
                new QueryStep<
                        PackageRequest, LookupAppIDInput, LookupAppIDOutput, LookupAppIDResult>(
                        HonorSteps.newLookupAppIDStep(
                                        "LookupAppID",
                                        PackageRequest.class,
                                        new StepAnnotations(
                                                "honor", "Honor", "Read the owned app ID."),
                                        operation,
                                        new ConnectionRef("honor", "honor"),
                                        input -> new LookupAppIDInput(input.packageName))
                                .branch("found", ReturnAppID.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHonorLookupAppID";
    }

    @Override
    public StepList<PackageRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:honor group-label:"Honor"
    // dex:explanation text:"Return the owned app ID."
    public static final class ReturnAppID implements Step<LookupAppIDResult> {
        @Override
        public Class<LookupAppIDResult> getInputType() {
            return LookupAppIDResult.class;
        }

        @Override
        public StepDecision execute(Context context, LookupAppIDResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
