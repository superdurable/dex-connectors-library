// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gowu;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.gowu.GowuSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the application information. */
public final class GetAccessClientFlow implements Flow<GetAccessClientFlow.ApplicationRequest> {
    /** Start this query for the application bound to this connection. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder
    public static final class ApplicationRequest {}

    private final QueryStep<
                    ApplicationRequest,
                    GetAccessClientInput,
                    AccessClientResult,
                    GetAccessClientResult>
            query;
    private final ReturnAccessClient complete = new ReturnAccessClient();

    /** Bind the Gowu query when the Worker registers this Flow. */
    public GetAccessClientFlow(Query<GetAccessClientInput, AccessClientResult> operation) {
        query =
                new QueryStep<
                        ApplicationRequest,
                        GetAccessClientInput,
                        AccessClientResult,
                        GetAccessClientResult>(
                        GowuSteps.newGetAccessClientStep(
                                        "GetAccessClient",
                                        ApplicationRequest.class,
                                        new StepAnnotations(
                                                "gowu",
                                                "Gowu",
                                                "Read the application information."),
                                        operation,
                                        new ConnectionRef("gowu", "gowu"),
                                        input -> new GetAccessClientInput())
                                .branch("found", ReturnAccessClient.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGowuGetAccessClient";
    }

    @Override
    public StepList<ApplicationRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:gowu group-label:"Gowu"
    // dex:explanation text:"Return the application information."
    public static final class ReturnAccessClient implements Step<GetAccessClientResult> {
        @Override
        public Class<GetAccessClientResult> getInputType() {
            return GetAccessClientResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetAccessClientResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
