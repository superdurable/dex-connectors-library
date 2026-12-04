// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.webflow.ListCollectionItemsFlow.ListCollectionItemsRequest;
import io.superdurable.dexconnectors.webflow.WebflowSteps.*;

/** List a page of staged CMS items. */
public final class ListCollectionItemsFlow implements Flow<ListCollectionItemsRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class ListCollectionItemsRequest {
        /** 24-character hexadecimal CMS collection ID. */
        public String collectionId;

        /** Page size up to 100. Zero uses the provider default. */
        public long limit;

        /** Zero-based page offset. */
        public long offset;
    }

    private final QueryStep<
                    ListCollectionItemsRequest,
                    ListCollectionItemsInput,
                    ListCollectionItemsOutput,
                    ListCollectionItemsResult>
            query;
    private final ReturnListCollectionItemsOutput complete = new ReturnListCollectionItemsOutput();

    /** Bind the Webflow query when the Worker registers this Flow. */
    public ListCollectionItemsFlow(
            Query<ListCollectionItemsInput, ListCollectionItemsOutput> operation) {
        query =
                new QueryStep<
                        ListCollectionItemsRequest,
                        ListCollectionItemsInput,
                        ListCollectionItemsOutput,
                        ListCollectionItemsResult>(
                        WebflowSteps.newListCollectionItemsStep(
                                        "ListCollectionItems",
                                        ListCollectionItemsRequest.class,
                                        new StepAnnotations(
                                                "list-collection-items",
                                                "Webflow CMS",
                                                "List a page of staged CMS items."),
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
        return "JavaWebflowListCollectionItems";
    }

    @Override
    public StepList<ListCollectionItemsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-collection-items group-label:"Webflow CMS"
    // dex:explanation text:"Return the Webflow result."
    public static final class ReturnListCollectionItemsOutput
            implements Step<ListCollectionItemsResult> {
        @Override
        public Class<ListCollectionItemsResult> getInputType() {
            return ListCollectionItemsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListCollectionItemsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
