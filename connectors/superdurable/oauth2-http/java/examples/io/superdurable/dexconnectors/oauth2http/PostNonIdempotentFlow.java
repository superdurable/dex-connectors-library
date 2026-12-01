// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.oauth2http.OAuth2HttpSteps.PostNonIdempotentResult;
import io.superdurable.dexconnectors.oauth2http.PostNonIdempotentFlow.Request;
import io.superdurable.dexconnectors.sdk.*;

/** Send one non-idempotent POST using the configured OAuth connection. */
public final class PostNonIdempotentFlow implements Flow<Request> {
    /** Input for this OAuth 2.0 HTTP operation. */
    public static final class Request {
        /** Path under the API base URL, starting with a slash. */
        public String path;

        /** Request body in UTF-8. Blank sends an empty body. */
        public String body;
    }

    private final MutationStep<
                    Request, PostNonIdempotentInput, SendRequestOutput, PostNonIdempotentResult>
            send;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public PostNonIdempotentFlow(Mutation<PostNonIdempotentInput, SendRequestOutput> operation) {
        send =
                new MutationStep<
                        Request,
                        PostNonIdempotentInput,
                        SendRequestOutput,
                        PostNonIdempotentResult>(
                        OAuth2HttpSteps.newPostNonIdempotentStep(
                                        "PostNonIdempotent",
                                        Request.class,
                                        new StepAnnotations(
                                                "oauth2-http",
                                                "OAuth 2.0 HTTP",
                                                "Send one non-idempotent POST using the OAuth"
                                                        + " connection."),
                                        operation,
                                        new ConnectionRef("oauth2-http", "oauth2-http-api"),
                                        input ->
                                                new PostNonIdempotentInput(
                                                        input.path, "", null, null, input.body))
                                .branch("completed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaOAuth2HttpPostNonIdempotent";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(send).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:oauth2-http group-label:"OAuth 2.0 HTTP"
    // dex:explanation text:"Return the OAuth 2.0 HTTP postNonIdempotent result."
    public static final class ReturnResult implements Step<PostNonIdempotentResult> {
        @Override
        public Class<PostNonIdempotentResult> getInputType() {
            return PostNonIdempotentResult.class;
        }

        @Override
        public StepDecision execute(Context context, PostNonIdempotentResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
