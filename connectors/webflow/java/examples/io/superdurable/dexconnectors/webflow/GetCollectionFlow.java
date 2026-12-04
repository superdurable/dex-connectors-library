// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.webflow.GetCollectionFlow.GetCollectionRequest;
import io.superdurable.dexconnectors.webflow.WebflowSteps.*;

/** Read a CMS collection and its schema. */
public final class GetCollectionFlow implements Flow<GetCollectionRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class GetCollectionRequest {
        /** 24-character hexadecimal CMS collection ID. */
        public String collectionId;
    }

    private final QueryStep<
                    GetCollectionRequest,
                    GetCollectionInput,
                    GetCollectionOutput,
                    GetCollectionResult>
            query;
    private final ReturnGetCollectionOutput complete = new ReturnGetCollectionOutput();

    /** Bind the Webflow query when the Worker registers this Flow. */
    public GetCollectionFlow(Query<GetCollectionInput, GetCollectionOutput> operation) {
        query =
                new QueryStep<
                        GetCollectionRequest,
                        GetCollectionInput,
                        GetCollectionOutput,
                        GetCollectionResult>(
                        WebflowSteps.newGetCollectionStep(
                                        "GetCollection",
                                        GetCollectionRequest.class,
                                        new StepAnnotations(
                                                "get-collection",
                                                "Webflow CMS",
                                                "Read a CMS collection and its schema."),
                                        operation,
                                        new ConnectionRef("webflow", "webflow"),
                                        input -> new GetCollectionInput(input.collectionId))
                                .branch("found", ReturnGetCollectionOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaWebflowGetCollection";
    }

    @Override
    public StepList<GetCollectionRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-collection group-label:"Webflow CMS"
    // dex:explanation text:"Return the Webflow result."
    public static final class ReturnGetCollectionOutput implements Step<GetCollectionResult> {
        @Override
        public Class<GetCollectionResult> getInputType() {
            return GetCollectionResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCollectionResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
