// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressRefusalException;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

final class FunctionMutations {
    private FunctionMutations() {}

    static final class Update
            extends FunctionMutation<UpdateFunctionDescriptionInput, FunctionDetails> {
        Update(LambdaClient client) {
            super(client, "updateFunctionDescription", "PUT", new FunctionDetails("", ""));
        }

        @Override
        String path(UpdateFunctionDescriptionInput input) {
            if (input == null
                    || !FunctionQueries.validName(input.functionName)
                    || input.description.getBytes(StandardCharsets.UTF_8).length > 256) return null;
            return LambdaClient.FUNCTIONS + "/" + input.functionName + "/configuration";
        }

        @Override
        byte[] body(UpdateFunctionDescriptionInput input) {
            String json;
            try {
                json =
                        LambdaClient.JSON
                                .writer()
                                .without(
                                        com.fasterxml.jackson.core.json.JsonWriteFeature
                                                .WRITE_HEX_UPPER_CASE
                                                .mappedFeature())
                                .writeValueAsString(
                                        LambdaClient.JSON
                                                .createObjectNode()
                                                .put("Description", input.description));
            } catch (com.fasterxml.jackson.core.JsonProcessingException impossible) {
                throw new IllegalStateException("Lambda description could not be encoded");
            }
            String escaped =
                    json.replace("&", "\\u0026")
                            .replace("<", "\\u003c")
                            .replace(">", "\\u003e")
                            .replace("\u2028", "\\u2028")
                            .replace("\u2029", "\\u2029");
            return escaped.getBytes(StandardCharsets.UTF_8);
        }

        @Override
        MutationAttempt<FunctionDetails> classify(
                Call call, UpdateFunctionDescriptionInput input, LambdaClient.Exchange response) {
            if (response.status == 409)
                return retry(
                        FailureKind.RATE_LIMIT,
                        "Lambda cannot update the function yet",
                        response.delay);
            if (response.status != 200) {
                if (definiteRefusal(call, response)) {
                    if (response.status == 404) return success("missing", empty);
                    return refused(response.status);
                }
                return retry(
                        FailureKind.TRANSPORT, "Lambda update outcome is unknown", Duration.ZERO);
            }
            if (response.bodyFailure != null) {
                String message =
                        response.bodyFailure == FailureKind.RESPONSE_TOO_LARGE
                                ? "Lambda response exceeded the configured limit"
                                : "Lambda response was interrupted";
                return retry(response.bodyFailure, message, Duration.ZERO);
            }
            try {
                FunctionDetails value =
                        FunctionQueries.function(LambdaClient.JSON.readTree(response.body));
                if (value != null && value.name.equals(input.functionName)) {
                    if (response.credentials.appearsIn(value.name)
                            || response.credentials.appearsIn(value.arn))
                        return credentialsInvalid(call);
                    return success("updated", value);
                }
            } catch (IOException invalid) {
                // The provider may have applied the update despite returning malformed metadata.
            }
            return retry(
                    FailureKind.PROTOCOL, "Lambda returned invalid function JSON", Duration.ZERO);
        }
    }

    static final class Delete extends FunctionMutation<DeleteFunctionInput, FunctionWriteResult> {
        Delete(LambdaClient client) {
            super(client, "deleteFunction", "DELETE", new FunctionWriteResult(false));
        }

        @Override
        String path(DeleteFunctionInput input) {
            return input != null && FunctionQueries.validName(input.functionName)
                    ? LambdaClient.FUNCTIONS + "/" + input.functionName
                    : null;
        }

        @Override
        byte[] body(DeleteFunctionInput ignored) {
            return null;
        }

        @Override
        MutationAttempt<FunctionWriteResult> classify(
                Call call, DeleteFunctionInput input, LambdaClient.Exchange response) {
            boolean refused = definiteRefusal(call, response);
            if (response.status == 204 || response.status == 404 && refused)
                return success("deleted", new FunctionWriteResult(true));
            if (refused) return refused(response.status);
            return retry(
                    FailureKind.TRANSPORT, "Lambda deletion outcome is unknown", Duration.ZERO);
        }
    }

    private abstract static class FunctionMutation<I, O> implements Mutation<I, O> {
        private final LambdaClient client;
        private final String operation, method;
        final O empty;
        private final MutationDefinition definition;

        FunctionMutation(LambdaClient client, String operation, String method, O empty) {
            this.client = client;
            this.operation = operation;
            this.method = method;
            this.empty = empty;
            this.definition = LambdaClient.definition(operation, MutationDefinition.class);
        }

        @Override
        public MutationDefinition definition() {
            return definition;
        }

        @Override
        public String idempotencyKey(CallId callId, I ignored) {
            return callId.value();
        }

        abstract String path(I input);

        abstract byte[] body(I input);

        abstract MutationAttempt<O> classify(Call call, I input, LambdaClient.Exchange response);

        @Override
        public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
            String path = path(input);
            if (path == null)
                return branch("defect", FailureKind.VALIDATION, "Invalid Lambda operation input");
            LambdaClient.Exchange response;
            try {
                response = client.send(call, method, path, body(input));
            } catch (LambdaClient.CredentialFailure invalid) {
                return credentialsInvalid(call);
            } catch (IOException | AddressRefusalException unavailable) {
                return retry(FailureKind.TRANSPORT, "Lambda request failed", Duration.ZERO);
            }
            if (response.status == 429)
                return retry(
                        FailureKind.RATE_LIMIT, "Lambda rate limited the request", response.delay);
            if (response.status == 408 || response.status >= 500)
                return retry(
                        FailureKind.AVAILABILITY,
                        "Lambda is temporarily unavailable",
                        response.delay);
            return classify(call, input, response);
        }

        MutationAttempt<O> credentialsInvalid(Call call) {
            return repeated(call)
                    ? retry(
                            FailureKind.AUTHENTICATION,
                            "Lambda credentials became unavailable after an earlier send",
                            Duration.ZERO)
                    : branch(
                            "defect",
                            FailureKind.AUTHENTICATION,
                            "Lambda credentials are unavailable or invalid");
        }

        MutationAttempt<O> success(String route, O value) {
            return MutationAttempt.branch(route, value, Receipt.empty());
        }

        MutationAttempt<O> refused(int status) {
            return branch(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Lambda rejected HTTP " + status);
        }

        MutationAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return MutationAttempt.retry(
                    new Failure(kind, LambdaClient.PROVIDER, operation, message), delay);
        }

        private MutationAttempt<O> branch(String route, FailureKind kind, String message) {
            return MutationAttempt.branch(
                    route,
                    empty,
                    Receipt.empty(),
                    new Failure(kind, LambdaClient.PROVIDER, operation, message));
        }
    }

    private static boolean repeated(Call call) {
        return call.getContext() != null && call.getContext().getAttempt() > 1;
    }

    private static boolean definiteRefusal(Call call, LambdaClient.Exchange response) {
        if (repeated(call) || response.bodyFailure != null) return false;
        switch (response.status) {
            case 400:
            case 401:
            case 403:
            case 404:
            case 411:
            case 413:
            case 414:
            case 415:
            case 422:
                break;
            default:
                return false;
        }
        try {
            JsonNode document = LambdaClient.JSON.readTree(response.body);
            return document != null
                    && document.isObject()
                    && !FunctionQueries.text(document, "message").isEmpty()
                    && FunctionQueries.text(document, "FunctionArn").isEmpty();
        } catch (IOException malformed) {
            return false;
        }
    }
}
