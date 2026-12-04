// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.upyun;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.upyun.UpyunSteps.*;

/** Read the storage usage. */
public final class GetServiceUsageFlow implements Flow<GetServiceUsageFlow.UsageRequest> {
    /** Start this query for the bucket bound to the connection. */
    @com.fasterxml.jackson.annotation.JsonIgnoreProperties(ignoreUnknown = true)
    public static final class UsageRequest {}

    private final QueryStep<
                    UsageRequest,
                    GetServiceUsageInput,
                    GetServiceUsageOutput,
                    GetServiceUsageResult>
            query;
    private final ReturnServiceUsage complete = new ReturnServiceUsage();

    /** Bind the Upyun query when the Worker registers this Flow. */
    public GetServiceUsageFlow(Query<GetServiceUsageInput, GetServiceUsageOutput> operation) {
        query =
                new QueryStep<
                        UsageRequest,
                        GetServiceUsageInput,
                        GetServiceUsageOutput,
                        GetServiceUsageResult>(
                        UpyunSteps.newGetServiceUsageStep(
                                        "GetServiceUsage",
                                        UsageRequest.class,
                                        new StepAnnotations(
                                                "upyun", "Upyun", "Read the storage usage."),
                                        operation,
                                        new ConnectionRef("upyun", "upyun"),
                                        input -> new GetServiceUsageInput())
                                .branch("read", ReturnServiceUsage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaUpyunGetServiceUsage";
    }

    @Override
    public StepList<UsageRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:upyun group-label:"Upyun"
    // dex:explanation text:"Return the storage usage."
    public static final class ReturnServiceUsage implements Step<GetServiceUsageResult> {
        @Override
        public Class<GetServiceUsageResult> getInputType() {
            return GetServiceUsageResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetServiceUsageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
