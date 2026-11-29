// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alibaba;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.alibaba.DescribeRegionsFlow.RegionSelection;
import io.superdurable.dexconnectors.alibaba.RegionSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List the ECS regions returned by Alibaba. */
public final class DescribeRegionsFlow implements Flow<RegionSelection> {
    /** Selection entered when starting the region query. */
    @com.fasterxml.jackson.annotation.JsonIgnoreProperties(ignoreUnknown = true)
    public static final class RegionSelection {}

    private final QueryStep<
                    RegionSelection,
                    DescribeRegionsInput,
                    DescribeRegionsOutput,
                    DescribeRegionsResult>
            query;
    private final ReturnDescribeRegionsOutput complete = new ReturnDescribeRegionsOutput();

    /** Bind the Alibaba query when the Worker registers this Flow. */
    public DescribeRegionsFlow(Query<DescribeRegionsInput, DescribeRegionsOutput> operation) {
        query =
                new QueryStep<
                        RegionSelection,
                        DescribeRegionsInput,
                        DescribeRegionsOutput,
                        DescribeRegionsResult>(
                        RegionSteps.newDescribeRegionsStep(
                                        "DescribeRegions",
                                        RegionSelection.class,
                                        new StepAnnotations(
                                                "alibaba", "Alibaba", "Read the ECS regions."),
                                        operation,
                                        new ConnectionRef("alibaba", "alibaba"),
                                        input -> new DescribeRegionsInput())
                                .branch("fetched", ReturnDescribeRegionsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAlibabaDescribeRegions";
    }

    @Override
    public StepList<RegionSelection> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:alibaba group-label:"Alibaba"
    // dex:explanation text:"Return the Alibaba result."
    public static final class ReturnDescribeRegionsOutput implements Step<DescribeRegionsResult> {
        @Override
        public Class<DescribeRegionsResult> getInputType() {
            return DescribeRegionsResult.class;
        }

        @Override
        public StepDecision execute(Context context, DescribeRegionsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
