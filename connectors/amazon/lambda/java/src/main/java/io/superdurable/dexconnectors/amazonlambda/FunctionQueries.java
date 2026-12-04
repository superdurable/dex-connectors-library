// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressRefusalException;

import java.io.IOException;
import java.io.UnsupportedEncodingException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.*;
import java.util.regex.Pattern;

final class FunctionQueries {
    private static final Pattern NAME = Pattern.compile("[A-Za-z0-9_-]{1,64}");

    private FunctionQueries() {}

    static final class Get extends FunctionQuery<GetFunctionInput, FunctionDetails> {
        Get(LambdaClient client) {
            super(client, "getFunction", "found", new FunctionDetails("", ""));
        }

        @Override
        String path(GetFunctionInput input) {
            if (input == null || !validName(input.functionName)) return null;
            return LambdaClient.FUNCTIONS + "/" + input.functionName;
        }

        @Override
        FunctionDetails decode(GetFunctionInput input, JsonNode document) throws IOException {
            FunctionDetails details = function(field(document, "Configuration"));
            return details != null && details.name.equals(input.functionName) ? details : null;
        }
    }

    static final class ListPage extends FunctionQuery<ListFunctionsInput, FunctionPage> {
        ListPage(LambdaClient client) {
            super(client, "listFunctions", "listed", new FunctionPage(null, ""));
        }

        @Override
        String path(ListFunctionsInput input) {
            if (input == null
                    || input.marker.getBytes(StandardCharsets.UTF_8).length > 2048
                    || input.marker.contains("\r")
                    || input.marker.contains("\n")
                    || input.maxItems < 0
                    || input.maxItems > 50) return null;
            List<String> parameters = new ArrayList<>();
            if (!input.marker.isEmpty()) parameters.add("Marker=" + encode(input.marker));
            if (input.maxItems > 0) parameters.add("MaxItems=" + input.maxItems);
            return LambdaClient.FUNCTIONS
                    + (parameters.isEmpty() ? "" : "?" + String.join("&", parameters));
        }

        @Override
        FunctionPage decode(ListFunctionsInput input, JsonNode document) throws IOException {
            JsonNode listed = field(document, "Functions");
            String marker = text(document, "NextMarker");
            if (!listed.isArray()
                    || listed.size() > 50
                    || marker.getBytes(StandardCharsets.UTF_8).length > 2048) return null;
            List<FunctionDetails> functions = new ArrayList<>();
            for (JsonNode item : listed) {
                FunctionDetails function = function(item);
                if (function == null) return null;
                functions.add(function);
            }
            return new FunctionPage(functions, marker);
        }
    }

    private abstract static class FunctionQuery<I, O> implements Query<I, O> {
        private final LambdaClient client;
        private final String operation, success;
        private final O empty;
        private final QueryDefinition definition;

        FunctionQuery(LambdaClient client, String operation, String success, O empty) {
            this.client = client;
            this.operation = operation;
            this.success = success;
            this.empty = empty;
            this.definition = LambdaClient.definition(operation, QueryDefinition.class);
        }

        @Override
        public QueryDefinition definition() {
            return definition;
        }

        abstract String path(I input);

        abstract O decode(I input, JsonNode document) throws IOException;

        @Override
        public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            String path = path(input);
            if (path == null)
                return failed("defect", FailureKind.VALIDATION, "Invalid Lambda operation input");
            LambdaClient.Exchange response;
            try {
                response = client.send(call, "GET", path, null);
            } catch (LambdaClient.CredentialFailure invalid) {
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Lambda credentials are unavailable or invalid");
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
            if (response.status == 404 && operation.equals("getFunction"))
                return QueryAttempt.branch("missing", empty, Receipt.empty());
            if (response.status != 200)
                return failed(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "Lambda rejected HTTP " + response.status);
            if (response.bodyFailure == FailureKind.RESPONSE_TOO_LARGE)
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Lambda response exceeded the configured limit");
            if (response.bodyFailure != null)
                return retry(
                        FailureKind.TRANSPORT, "Lambda response was interrupted", Duration.ZERO);
            try {
                O value = decode(input, LambdaClient.JSON.readTree(response.body));
                if (value != null) {
                    if (containsSecret(LambdaClient.JSON.valueToTree(value), response.credentials))
                        return failed(
                                "defect",
                                FailureKind.AUTHENTICATION,
                                "Lambda credentials are unavailable or invalid");
                    return QueryAttempt.branch(success, value, Receipt.empty());
                }
            } catch (IOException invalid) {
                // Invalid provider fields share the protocol rejection below.
            }
            return failed(
                    "invalidResponse",
                    FailureKind.PROTOCOL,
                    "Lambda returned invalid function JSON");
        }

        private QueryAttempt<O> failed(String route, FailureKind kind, String message) {
            return QueryAttempt.branch(
                    route,
                    empty,
                    Receipt.empty(),
                    new Failure(kind, LambdaClient.PROVIDER, operation, message));
        }

        private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return QueryAttempt.retry(
                    new Failure(kind, LambdaClient.PROVIDER, operation, message), delay);
        }
    }

    static boolean validName(String value) {
        return NAME.matcher(value).matches();
    }

    static FunctionDetails function(JsonNode node) throws IOException {
        String name = text(node, "FunctionName"), arn = text(node, "FunctionArn");
        return name.isEmpty() || arn.isEmpty() ? null : new FunctionDetails(name, arn);
    }

    static String text(JsonNode node, String name) throws IOException {
        JsonNode child = field(node, name);
        if (child.isMissingNode() || child.isNull()) return "";
        if (!child.isTextual()) throw new IOException("Invalid Lambda response field");
        return child.textValue();
    }

    static JsonNode field(JsonNode node, String name) {
        if (node == null) return com.fasterxml.jackson.databind.node.MissingNode.getInstance();
        JsonNode exact = node.get(name);
        if (exact != null) return exact;
        Iterator<Map.Entry<String, JsonNode>> fields = node.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            if (name.equalsIgnoreCase(field.getKey())) return field.getValue();
        }
        return com.fasterxml.jackson.databind.node.MissingNode.getInstance();
    }

    private static boolean containsSecret(JsonNode value, LambdaCredentials credentials) {
        if (value.isTextual()) return credentials.appearsIn(value.textValue());
        for (JsonNode child : value) if (containsSecret(child, credentials)) return true;
        return false;
    }

    private static String encode(String value) {
        try {
            return URLEncoder.encode(value, "UTF-8")
                    .replace("+", "%20")
                    .replace("*", "%2A")
                    .replace("%7E", "~");
        } catch (UnsupportedEncodingException impossible) {
            throw new IllegalStateException("UTF-8 required", impossible);
        }
    }
}
