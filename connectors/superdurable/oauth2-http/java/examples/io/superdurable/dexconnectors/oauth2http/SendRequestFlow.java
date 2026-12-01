// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.oauth2http.OAuth2HttpSteps.SendRequestResult;
import io.superdurable.dexconnectors.oauth2http.SendRequestFlow.Request;
import io.superdurable.dexconnectors.sdk.*;

/** Read one API path using the configured OAuth connection. */
public final class SendRequestFlow implements Flow<Request> {
    /** Input for this OAuth 2.0 HTTP operation. */
    public static final class Request {
        /** Path under the API base URL, starting with a slash. */
        public String path;
    }

    private final MutationStep<Request, SendRequestInput, SendRequestOutput, SendRequestResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Mutation when registering the Worker. */
    public SendRequestFlow(Mutation<SendRequestInput, SendRequestOutput> operation) {
        read =
                new MutationStep<Request, SendRequestInput, SendRequestOutput, SendRequestResult>(
                        OAuth2HttpSteps.newSendRequestStep(
                                        "SendRequest",
                                        Request.class,
                                        new StepAnnotations(
                                                "oauth2-http",
                                                "OAuth 2.0 HTTP",
                                                "Read one API path using the configured OAuth"
                                                        + " connection."),
                                        operation,
                                        new ConnectionRef("oauth2-http", "oauth2-http-api"),
                                        input ->
                                                new SendRequestInput(
                                                        "GET", input.path, "", null, null, "", ""))
                                .branch("completed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaOAuth2HttpSendRequest";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:oauth2-http group-label:"OAuth 2.0 HTTP"
    // dex:explanation text:"Return the OAuth 2.0 HTTP sendRequest result."
    public static final class ReturnResult implements Step<SendRequestResult> {
        @Override
        public Class<SendRequestResult> getInputType() {
            return SendRequestResult.class;
        }

        @Override
        public StepDecision execute(Context context, SendRequestResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
