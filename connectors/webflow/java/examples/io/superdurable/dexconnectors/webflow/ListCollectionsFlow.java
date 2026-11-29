// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.webflow.ListCollectionsFlow.ListCollectionsRequest;
import io.superdurable.dexconnectors.webflow.WebflowSteps.*;

/** List CMS collections in a site. */
public final class ListCollectionsFlow implements Flow<ListCollectionsRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class ListCollectionsRequest {
        /** 24-character hexadecimal Webflow site ID. */
        public String siteId;
    }

    private final QueryStep<
                    ListCollectionsRequest,
                    ListCollectionsInput,
                    ListCollectionsOutput,
                    ListCollectionsResult>
            query;
    private final ReturnListCollectionsOutput complete = new ReturnListCollectionsOutput();

    /** Bind the Webflow query when the Worker registers this Flow. */
    public ListCollectionsFlow(Query<ListCollectionsInput, ListCollectionsOutput> operation) {
        query =
                new QueryStep<
                        ListCollectionsRequest,
                        ListCollectionsInput,
                        ListCollectionsOutput,
                        ListCollectionsResult>(
                        WebflowSteps.newListCollectionsStep(
                                        "ListCollections",
                                        ListCollectionsRequest.class,
                                        new StepAnnotations(
                                                "list-collections",
                                                "Webflow CMS",
                                                "List CMS collections in a site."),
                                        operation,
                                        new ConnectionRef("webflow", "webflow"),
                                        input -> new ListCollectionsInput(input.siteId))
                                .branch("listed", ReturnListCollectionsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaWebflowListCollections";
    }

    @Override
    public StepList<ListCollectionsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:list-collections group-label:"Webflow CMS"
    // dex:explanation text:"Return the Webflow result."
    public static final class ReturnListCollectionsOutput implements Step<ListCollectionsResult> {
        @Override
        public Class<ListCollectionsResult> getInputType() {
            return ListCollectionsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListCollectionsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
