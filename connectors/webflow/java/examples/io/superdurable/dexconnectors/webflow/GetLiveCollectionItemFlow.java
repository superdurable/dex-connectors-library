// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.webflow.GetLiveCollectionItemFlow.GetLiveCollectionItemRequest;
import io.superdurable.dexconnectors.webflow.WebflowSteps.*;

/** Read a published CMS item. */
public final class GetLiveCollectionItemFlow implements Flow<GetLiveCollectionItemRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class GetLiveCollectionItemRequest {
        /** 24-character hexadecimal CMS collection ID. */
        public String collectionId;

        /** 24-character hexadecimal CMS item ID. */
        public String itemId;
    }

    private final QueryStep<
                    GetLiveCollectionItemRequest,
                    GetCollectionItemInput,
                    GetCollectionItemOutput,
                    GetLiveCollectionItemResult>
            query;
    private final ReturnGetCollectionItemOutput complete = new ReturnGetCollectionItemOutput();

    /** Bind the Webflow query when the Worker registers this Flow. */
    public GetLiveCollectionItemFlow(
            Query<GetCollectionItemInput, GetCollectionItemOutput> operation) {
        query =
                new QueryStep<
                        GetLiveCollectionItemRequest,
                        GetCollectionItemInput,
                        GetCollectionItemOutput,
                        GetLiveCollectionItemResult>(
                        WebflowSteps.newGetLiveCollectionItemStep(
                                        "GetLiveCollectionItem",
                                        GetLiveCollectionItemRequest.class,
                                        new StepAnnotations(
                                                "get-live-collection-item",
                                                "Webflow CMS",
                                                "Read a published CMS item."),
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
        return "JavaWebflowGetLiveCollectionItem";
    }

    @Override
    public StepList<GetLiveCollectionItemRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-live-collection-item group-label:"Webflow CMS"
    // dex:explanation text:"Return the Webflow result."
    public static final class ReturnGetCollectionItemOutput
            implements Step<GetLiveCollectionItemResult> {
        @Override
        public Class<GetLiveCollectionItemResult> getInputType() {
            return GetLiveCollectionItemResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetLiveCollectionItemResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
