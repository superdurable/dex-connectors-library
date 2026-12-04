// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.contentful.ContentfulSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of content types. */
public final class ListContentTypesFlow implements Flow<ContentfulPageInput> {
    private final QueryStep<
                    ContentfulPageInput,
                    ContentfulPageInput,
                    ContentfulReadOutput,
                    ListContentTypesResult>
            query;
    private final ReturnContentfulReadOutput complete = new ReturnContentfulReadOutput();

    /** Bind the Contentful query when the Worker registers this Flow. */
    public ListContentTypesFlow(Query<ContentfulPageInput, ContentfulReadOutput> operation) {
        query =
                new QueryStep<
                        ContentfulPageInput,
                        ContentfulPageInput,
                        ContentfulReadOutput,
                        ListContentTypesResult>(
                        ContentfulSteps.newListContentTypesStep(
                                        "ListContentTypes",
                                        ContentfulPageInput.class,
                                        new StepAnnotations(
                                                "contentful",
                                                "Contentful",
                                                "List one page of content types."),
                                        operation,
                                        new ConnectionRef("contentful", "contentful"),
                                        input -> input)
                                .branch("listed", ReturnContentfulReadOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaContentfulListContentTypes";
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
    // dex:explanation text:"Return the listContentTypes result."
    public static final class ReturnContentfulReadOutput implements Step<ListContentTypesResult> {
        @Override
        public Class<ListContentTypesResult> getInputType() {
            return ListContentTypesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListContentTypesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
