// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.contentful.ContentfulSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of environment locales. */
public final class ListLocalesFlow implements Flow<ContentfulPageInput> {
    private final QueryStep<
                    ContentfulPageInput,
                    ContentfulPageInput,
                    ContentfulReadOutput,
                    ListLocalesResult>
            query;
    private final ReturnContentfulReadOutput complete = new ReturnContentfulReadOutput();

    /** Bind the Contentful query when the Worker registers this Flow. */
    public ListLocalesFlow(Query<ContentfulPageInput, ContentfulReadOutput> operation) {
        query =
                new QueryStep<
                        ContentfulPageInput,
                        ContentfulPageInput,
                        ContentfulReadOutput,
                        ListLocalesResult>(
                        ContentfulSteps.newListLocalesStep(
                                        "ListLocales",
                                        ContentfulPageInput.class,
                                        new StepAnnotations(
                                                "contentful",
                                                "Contentful",
                                                "List one page of environment locales."),
                                        operation,
                                        new ConnectionRef("contentful", "contentful"),
                                        input -> input)
                                .branch("listed", ReturnContentfulReadOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaContentfulListLocales";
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
    // dex:explanation text:"Return the listLocales result."
    public static final class ReturnContentfulReadOutput implements Step<ListLocalesResult> {
        @Override
        public Class<ListLocalesResult> getInputType() {
            return ListLocalesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListLocalesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
