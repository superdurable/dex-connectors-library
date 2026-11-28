// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jiguang;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.jiguang.ApplicationTagSteps.*;
import io.superdurable.dexconnectors.jiguang.ListApplicationTagsFlow.ApplicationTagsRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Read the application tag names in provider order. */
public final class ListApplicationTagsFlow implements Flow<ApplicationTagsRequest> {
    /** Form input for this Jiguang Flow. */
    @com.fasterxml.jackson.databind.annotation.JsonSerialize
    public static final class ApplicationTagsRequest {
        /** Create a request for Dex Web. */
        public ApplicationTagsRequest() {}
    }

    private final QueryStep<
                    ApplicationTagsRequest,
                    ListApplicationTagsInput,
                    ApplicationTags,
                    ListApplicationTagsResult>
            query;
    private final ReturnApplicationTags complete = new ReturnApplicationTags();

    /** Bind the Jiguang query when the Worker registers this Flow. */
    public ListApplicationTagsFlow(Query<ListApplicationTagsInput, ApplicationTags> operation) {
        query =
                new QueryStep<
                        ApplicationTagsRequest,
                        ListApplicationTagsInput,
                        ApplicationTags,
                        ListApplicationTagsResult>(
                        ApplicationTagSteps.newListApplicationTagsStep(
                                        "ListApplicationTags",
                                        ApplicationTagsRequest.class,
                                        new StepAnnotations(
                                                "tags",
                                                "Jiguang application tags",
                                                "Read the tag names assigned to the JPush"
                                                    + " application."),
                                        operation,
                                        new ConnectionRef("jiguang", "jiguang"),
                                        input -> new ListApplicationTagsInput())
                                .branch("listed", ReturnApplicationTags.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaJiguangListApplicationTags";
    }

    @Override
    public StepList<ApplicationTagsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tags group-label:"Jiguang application tags"
    // dex:explanation text:"Return the Jiguang result."
    public static final class ReturnApplicationTags implements Step<ListApplicationTagsResult> {
        @Override
        public Class<ListApplicationTagsResult> getInputType() {
            return ListApplicationTagsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListApplicationTagsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
