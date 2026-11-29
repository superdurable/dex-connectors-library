// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.webflow.GetCollectionItemFlow.GetCollectionItemRequest;
import io.superdurable.dexconnectors.webflow.WebflowSteps.*;

/** Read a staged CMS item. */
public final class GetCollectionItemFlow implements Flow<GetCollectionItemRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class GetCollectionItemRequest {
        /** 24-character hexadecimal CMS collection ID. */
        public String collectionId;

        /** 24-character hexadecimal CMS item ID. */
        public String itemId;
    }

    private final QueryStep<
                    GetCollectionItemRequest,
                    GetCollectionItemInput,
                    GetCollectionItemOutput,
                    GetCollectionItemResult>
            query;
    private final ReturnGetCollectionItemOutput complete = new ReturnGetCollectionItemOutput();

    /** Bind the Webflow query when the Worker registers this Flow. */
    public GetCollectionItemFlow(Query<GetCollectionItemInput, GetCollectionItemOutput> operation) {
        query =
                new QueryStep<
                        GetCollectionItemRequest,
                        GetCollectionItemInput,
                        GetCollectionItemOutput,
                        GetCollectionItemResult>(
                        WebflowSteps.newGetCollectionItemStep(
                                        "GetCollectionItem",
                                        GetCollectionItemRequest.class,
                                        new StepAnnotations(
                                                "get-collection-item",
                                                "Webflow CMS",
                                                "Read a staged CMS item."),
                                        operation,
                                        new ConnectionRef("webflow", "webflow"),
                                        input ->
                                                new GetCollectionItemInput(
                                                        input.collectionId, input.itemId))
                                .branch("found", ReturnGetCollectionItemOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaWebflowGetCollectionItem";
    }

    @Override
    public StepList<GetCollectionItemRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-collection-item group-label:"Webflow CMS"
    // dex:explanation text:"Return the Webflow result."
    public static final class ReturnGetCollectionItemOutput
            implements Step<GetCollectionItemResult> {
        @Override
        public Class<GetCollectionItemResult> getInputType() {
            return GetCollectionItemResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCollectionItemResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
