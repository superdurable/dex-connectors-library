// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dataeyes;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.dataeyes.ReadWebPageFlow.WebPageRequest;
import io.superdurable.dexconnectors.dataeyes.WebPageSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a public HTTPS page as Markdown. */
public final class ReadWebPageFlow implements Flow<WebPageRequest> {
    /** Form input for this DataEyes Flow. */
    public static final class WebPageRequest {
        /** Read a public HTTPS page as Markdown. */
        public String url;

        /** Create a request for Dex Web. */
        public WebPageRequest() {}

        /** Select the page content to read. */
        public WebPageRequest(String url) {
            this.url = url;
        }
    }

    private final QueryStep<WebPageRequest, ReadWebPageInput, ReadWebPageOutput, ReadWebPageResult>
            query;
    private final ReturnReadWebPageOutput complete = new ReturnReadWebPageOutput();

    /** Bind the DataEyes query when the Worker registers this Flow. */
    public ReadWebPageFlow(Query<ReadWebPageInput, ReadWebPageOutput> operation) {
        query =
                new QueryStep<
                        WebPageRequest, ReadWebPageInput, ReadWebPageOutput, ReadWebPageResult>(
                        WebPageSteps.newReadWebPageStep(
                                        "ReadWebPage",
                                        WebPageRequest.class,
                                        new StepAnnotations(
                                                "reader",
                                                "DataEyes page content",
                                                "Read a public HTTPS page as Markdown."),
                                        operation,
                                        new ConnectionRef("dataeyes", "dataeyes"),
                                        input -> new ReadWebPageInput(input.url))
                                .branch("found", ReturnReadWebPageOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaDataEyesReadWebPage";
    }

    @Override
    public StepList<WebPageRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:reader group-label:"DataEyes page content"
    // dex:explanation text:"Return the DataEyes result."
    public static final class ReturnReadWebPageOutput implements Step<ReadWebPageResult> {
        @Override
        public Class<ReadWebPageResult> getInputType() {
            return ReadWebPageResult.class;
        }

        @Override
        public StepDecision execute(Context context, ReadWebPageResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
