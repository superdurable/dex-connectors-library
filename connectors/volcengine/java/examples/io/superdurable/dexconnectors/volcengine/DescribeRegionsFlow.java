// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.volcengine;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.volcengine.DescribeRegionsFlow.RegionSelection;
import io.superdurable.dexconnectors.volcengine.RegionSteps.*;

/** List the ECS regions returned by Volcengine. */
public final class DescribeRegionsFlow implements Flow<RegionSelection> {
    /** Selection entered when starting the region query. */
    public static final class RegionSelection {
        /** Page size from 1 to 20. Zero selects ten regions. */
        public long maxResults;

        /** Provider cursor for the next page. Empty starts at the first page. */
        public String nextToken;
    }

    private final QueryStep<
                    RegionSelection,
                    DescribeRegionsInput,
                    DescribeRegionsOutput,
                    DescribeRegionsResult>
            query;
    private final ReturnDescribeRegionsOutput complete = new ReturnDescribeRegionsOutput();

    /** Bind the Volcengine query when the Worker registers this Flow. */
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
                                                "volcengine",
                                                "Volcengine",
                                                "Read the ECS regions."),
                                        operation,
                                        new ConnectionRef("volcengine", "volcengine"),
                                        input ->
                                                new DescribeRegionsInput(
                                                        input.maxResults, input.nextToken))
                                .branch("listed", ReturnDescribeRegionsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaVolcengineDescribeRegions";
    }

    @Override
    public StepList<RegionSelection> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:volcengine group-label:"Volcengine"
    // dex:explanation text:"Return the Volcengine result."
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
