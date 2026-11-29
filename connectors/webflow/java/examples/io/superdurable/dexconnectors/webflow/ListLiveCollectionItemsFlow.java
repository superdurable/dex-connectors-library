// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.webflow.ListLiveCollectionItemsFlow.ListLiveCollectionItemsRequest;
import io.superdurable.dexconnectors.webflow.WebflowSteps.*;

/** List a page of published CMS items. */
public final class ListLiveCollectionItemsFlow implements Flow<ListLiveCollectionItemsRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class ListLiveCollectionItemsRequest {
        /** 24-character hexadecimal CMS collection ID. */
        public String collectionId;

        /** Page size up to 100. Zero uses the provider default. */
        public long limit;

        /** Zero-based page offset. */
        public long offset;
    }

    private final QueryStep<
                    ListLiveCollectionItemsRequest,
                    ListCollectionItemsInput,
                    ListCollectionItemsOutput,
                    ListLiveCollectionItemsResult>
            query;
    private final ReturnListCollectionItemsOutput complete = new ReturnListCollectionItemsOutput();

    /** Bind the Webflow query when the Worker registers this Flow. */
    public ListLiveCollectionItemsFlow(
            Query<ListCollectionItemsInput, ListCollectionItemsOutput> operation) {
        query =
                new QueryStep<
                        ListLiveCollectionItemsRequest,
                        ListCollectionItemsInput,
                        ListCollectionItemsOutput,
                        ListLiveCollectionItemsResult>(
                        WebflowSteps.newListLiveCollectionItemsStep(
                                        "ListLiveCollectionItems",
                                        ListLiveCollectionItemsRequest.class,
                                        new StepAnnotations(
                                                "list-live-collection-items",
                                                "Webflow CMS",
                                                "List a page of published CMS items."),
                                        operation,
                                        new ConnectionRef("webflow", "webflow"),
                                        input ->
                                                new ListCollectionItemsInput(
                                                        input.collectionId,
                                                        input.limit,
                                                        input.offset))
                                .branch("listed", ReturnListCollectionItemsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaWebflowListLiveCollectionItems";
    }

    @Override
    public StepList<ListLiveCollectionItemsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-live-collection-items group-label:"Webflow CMS"
    // dex:explanation text:"Return the Webflow result."
    public static final class ReturnListCollectionItemsOutput
            implements Step<ListLiveCollectionItemsResult> {
        @Override
        public Class<ListLiveCollectionItemsResult> getInputType() {
            return ListLiveCollectionItemsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListLiveCollectionItemsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
