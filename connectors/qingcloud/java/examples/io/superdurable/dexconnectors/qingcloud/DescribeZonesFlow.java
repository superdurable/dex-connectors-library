// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qingcloud;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.qingcloud.QingCloudSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the zone list. */
public final class DescribeZonesFlow implements Flow<DescribeZonesFlow.ZoneRequest> {
    /** Start this query for the zones visible to this connection. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder
    public static final class ZoneRequest {}

    private final QueryStep<ZoneRequest, DescribeZonesInput, ZonesPage, DescribeZonesResult> query;
    private final ReturnZones complete = new ReturnZones();

    /** Bind the QingCloud query when the Worker registers this Flow. */
    public DescribeZonesFlow(Query<DescribeZonesInput, ZonesPage> operation) {
        query =
                new QueryStep<ZoneRequest, DescribeZonesInput, ZonesPage, DescribeZonesResult>(
                        QingCloudSteps.newDescribeZonesStep(
                                        "DescribeZones",
                                        ZoneRequest.class,
                                        new StepAnnotations(
                                                "qingcloud", "QingCloud", "Read the zone list."),
                                        operation,
                                        new ConnectionRef("qingcloud", "qingcloud"),
                                        input -> new DescribeZonesInput())
                                .branch("listed", ReturnZones.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaQingCloudDescribeZones";
    }

    @Override
    public StepList<ZoneRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:qingcloud group-label:"QingCloud"
    // dex:explanation text:"Return the zone list."
    public static final class ReturnZones implements Step<DescribeZonesResult> {
        @Override
        public Class<DescribeZonesResult> getInputType() {
            return DescribeZonesResult.class;
        }

        @Override
        public StepDecision execute(Context context, DescribeZonesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
