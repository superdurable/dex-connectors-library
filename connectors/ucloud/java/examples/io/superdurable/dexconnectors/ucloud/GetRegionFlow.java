// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.ucloud;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.ucloud.UCloudSteps.*;

/** Read the region list. */
public final class GetRegionFlow implements Flow<GetRegionFlow.RegionRequest> {
    /** Start this query for the regions visible to this connection. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder
    public static final class RegionRequest {}

    private final QueryStep<RegionRequest, GetRegionInput, GetRegionOutput, GetRegionResult> query;
    private final ReturnRegions complete = new ReturnRegions();

    /** Bind the UCloud query when the Worker registers this Flow. */
    public GetRegionFlow(Query<GetRegionInput, GetRegionOutput> operation) {
        query =
                new QueryStep<RegionRequest, GetRegionInput, GetRegionOutput, GetRegionResult>(
                        UCloudSteps.newGetRegionStep(
                                        "GetRegion",
                                        RegionRequest.class,
                                        new StepAnnotations(
                                                "ucloud", "UCloud", "Read the region list."),
                                        operation,
                                        new ConnectionRef("ucloud", "ucloud"),
                                        input -> new GetRegionInput())
                                .branch("found", ReturnRegions.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaUCloudGetRegion";
    }

    @Override
    public StepList<RegionRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:ucloud group-label:"UCloud"
    // dex:explanation text:"Return the region list."
    public static final class ReturnRegions implements Step<GetRegionResult> {
        @Override
        public Class<GetRegionResult> getInputType() {
            return GetRegionResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetRegionResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
