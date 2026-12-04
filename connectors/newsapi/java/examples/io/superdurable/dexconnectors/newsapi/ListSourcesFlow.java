// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.newsapi.ListSourcesFlow.PublisherDirectoryRequest;
import io.superdurable.dexconnectors.newsapi.NewsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List publishers in a language. */
public final class ListSourcesFlow implements Flow<PublisherDirectoryRequest> {
    /** Form input for this NewsAPI Flow. */
    public static final class PublisherDirectoryRequest {
        /** List publishers in a language. */
        public String language;

        /** Construct an empty request for Dex Web. */
        public PublisherDirectoryRequest() {}

        /** Select the fields used by the connector Step. */
        public PublisherDirectoryRequest(String language) {
            this.language = language;
        }
    }

    private final QueryStep<
                    PublisherDirectoryRequest, ListSourcesInput, SourcesPage, ListSourcesResult>
            query;
    private final ReturnSourcesPage complete = new ReturnSourcesPage();

    /** Bind the NewsAPI query when the Worker registers this Flow. */
    public ListSourcesFlow(Query<ListSourcesInput, SourcesPage> operation) {
        query =
                new QueryStep<
                        PublisherDirectoryRequest,
                        ListSourcesInput,
                        SourcesPage,
                        ListSourcesResult>(
                        NewsSteps.newListSourcesStep(
                                        "ListSources",
                                        PublisherDirectoryRequest.class,
                                        new StepAnnotations(
                                                "news",
                                                "NewsAPI news",
                                                "List publishers in a language."),
                                        operation,
                                        new ConnectionRef("newsapi", "newsapi"),
                                        input -> new ListSourcesInput("", input.language, ""))
                                .branch("listed", ReturnSourcesPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaNewsAPIListSources";
    }

    @Override
    public StepList<PublisherDirectoryRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:news group-label:"NewsAPI news"
    // dex:explanation text:"Return the NewsAPI result."
    public static final class ReturnSourcesPage implements Step<ListSourcesResult> {
        @Override
        public Class<ListSourcesResult> getInputType() {
            return ListSourcesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListSourcesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
