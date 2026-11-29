// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.contentful.ContentfulSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of published assets. */
public final class ListAssetsFlow implements Flow<ContentfulPageInput> {
    private final QueryStep<
                    ContentfulPageInput,
                    ContentfulPageInput,
                    ContentfulReadOutput,
                    ListAssetsResult>
            query;
    private final ReturnContentfulReadOutput complete = new ReturnContentfulReadOutput();

    /** Bind the Contentful query when the Worker registers this Flow. */
    public ListAssetsFlow(Query<ContentfulPageInput, ContentfulReadOutput> operation) {
        query =
                new QueryStep<
                        ContentfulPageInput,
                        ContentfulPageInput,
                        ContentfulReadOutput,
                        ListAssetsResult>(
                        ContentfulSteps.newListAssetsStep(
                                        "ListAssets",
                                        ContentfulPageInput.class,
                                        new StepAnnotations(
                                                "contentful",
                                                "Contentful",
                                                "List one page of published assets."),
                                        operation,
                                        new ConnectionRef("contentful", "contentful"),
                                        input -> input)
                                .branch("listed", ReturnContentfulReadOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaContentfulListAssets";
    }

    @Override
    public StepList<ContentfulPageInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:contentful group-label:"Contentful"
    // dex:explanation text:"Return the listAssets result."
    public static final class ReturnContentfulReadOutput implements Step<ListAssetsResult> {
        @Override
        public Class<ListAssetsResult> getInputType() {
            return ListAssetsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListAssetsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
