// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jinshuju;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.io.InputStream;
import java.time.Duration;
import java.time.Instant;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.function.Function;

/** The Jinshuju form query and its operation-specific Dex Step configuration. */
public final class FormDirectory {
    private static final String CONNECTOR = "jinshuju";
    private static final String OPERATION = "listFormsPage";
    private static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
                    .disable(MapperFeature.ALLOW_COERCION_OF_SCALARS)
                    .disable(
                            DeserializationFeature.ACCEPT_FLOAT_AS_INT,
                            DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES);

    static {
        com.fasterxml.jackson.databind.cfg.MutableCoercionConfig strings =
                JSON.coercionConfigFor(com.fasterxml.jackson.databind.type.LogicalType.Textual);
        for (com.fasterxml.jackson.databind.cfg.CoercionInputShape shape :
                new com.fasterxml.jackson.databind.cfg.CoercionInputShape[] {
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Integer,
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Float,
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Boolean
                }) {
            strings.setCoercion(shape, com.fasterxml.jackson.databind.cfg.CoercionAction.Fail);
        }
    }

    private static final QueryDefinition DEFINITION = loadDefinition();

    private FormDirectory() {}

    /** Select the first page or continue with the previous cursor. */
    public static final class ListFormsPageInput {
        /**
         * next is the opaque cursor returned by the previous page; blank starts at the first page.
         */
        public final String next;

        /** Restore ListFormsPageInput from Dex wire fields. */
        @JsonCreator
        public ListFormsPageInput(@JsonProperty("next") String next) {
            this.next = next == null ? "" : next;
        }
    }

    /** Concrete Dex Step input for a form result. */
    public static final class ListFormsPageResult extends QueryResult<ListFormsPageOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListFormsPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListFormsPageOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the form query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListFormsPageInput, ListFormsPageOutput, ListFormsPageResult>
                    newListFormsPageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListFormsPageInput, ListFormsPageOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListFormsPageInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Jinshuju connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListFormsPageResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListFormsPageOperation fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "jinshuju".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Jinshuju connection is missing"));
        if (!"jinshuju".equals(selected.getProvider()))
            throw new IllegalArgumentException("Jinshuju connection provider differs");
        long timeout = 10000000000L;
        int limit = 1 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "timeout":
                    if (value.isNull()) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Jinshuju timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isNull()) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Jinshuju response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Jinshuju configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("jinshuju", connectionName),
                        material -> {
                            JsonNode token = material.get("access_token");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid Jinshuju credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new ListFormsPageOperation(
                provider,
                new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one form list using bounded responses and a redirect-safe transport. */
    public static final class ListFormsPageOperation
            implements Query<ListFormsPageInput, ListFormsPageOutput> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private static final String ENDPOINT = "https://jinshuju.net/api/v1/forms";
        private final int maxResponseBytes;

        /** Use the fixed provider endpoint with the manifest timeout and response limit. */
        public ListFormsPageOperation(CredentialProvider<SecretString> credentials) {
            this(
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                    1 << 20);
        }

        /**
         * Bind the credential provider, caller-owned transport and maximum response size in bytes.
         */
        public ListFormsPageOperation(
                CredentialProvider<SecretString> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0 || maxResponseBytes > (16 << 20)) {
                throw new IllegalArgumentException("Jinshuju response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ListFormsPageOutput> invoke(Call call, ListFormsPageInput input)
                throws InterruptedException {
            if (input == null || !validCursor(input.next))
                return failed("defect", FailureKind.VALIDATION, "Invalid Jinshuju page cursor");
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | RuntimeException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid Jinshuju API token");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder(
                                    "GET",
                                    input.next.isEmpty()
                                            ? ENDPOINT
                                            : ENDPOINT + "?next=" + encodeCursor(input.next))
                            .header("Accept", "application/json")
                            .header("Authorization", "Bearer " + key.reveal())
                            .build();
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(response);
                if (status != 200)
                    return failed(
                            "providerRejected",
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION,
                            "Jinshuju rejected the request");
                byte[] body = response.readBoundedBody(maxResponseBytes);
                try {
                    return decodeForms(body, key);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Jinshuju response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "Jinshuju request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/jinshuju/operation-definitions.json";
        try (InputStream input = FormDirectory.class.getResourceAsStream(resource)) {
            QueryDefinition definition =
                    JSON.treeToValue(
                            JSON.readTree(Objects.requireNonNull(input)).get(OPERATION),
                            QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException error) {
            throw new ExceptionInInitializerError(error);
        }
    }

    private static QueryAttempt<ListFormsPageOutput> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT, "Jinshuju rate limited the form list", delay);
        return retry(FailureKind.AVAILABILITY, "Jinshuju is temporarily unavailable", delay);
    }

    private static boolean validCursor(String cursor) {
        return cursor != null
                && cursor.length() <= 256
                && cursor.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static String encodeCursor(String cursor) {
        try {
            return java.net.URLEncoder.encode(cursor, "UTF-8")
                    .replace("*", "%2A")
                    .replace("%7E", "~");
        } catch (java.io.UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }

    private static boolean validKey(String key) {
        return key.length() > 0
                && key.length() <= 1024
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class DirectoryResponse {
        public Long total, count;
        public String next;
        public WireItem[] data;
    }

    private static final class WireItem {
        public String name, token;
    }

    private static QueryAttempt<ListFormsPageOutput> decodeForms(byte[] body, SecretString key)
            throws IOException {
        DirectoryResponse page = JSON.readValue(body, DirectoryResponse.class);
        if (page == null) return invalid();
        String next = page.next == null ? "" : page.next;
        if (page.total == null
                || page.count == null
                || page.count < 0
                || page.count > 50
                || page.total < page.count
                || page.data == null
                || page.data.length != page.count
                || !validCursor(next)) return invalid();
        if (page.data == null) return invalid();
        java.util.List<ListFormsPageOutput.FormMetadata> values =
                new java.util.ArrayList<>(page.data.length);
        for (WireItem record : page.data) {
            if (record == null
                    || record.name == null
                    || record.name.isEmpty()
                    || record.token == null
                    || record.token.isEmpty()) return invalid();
            values.add(new ListFormsPageOutput.FormMetadata(record.name, record.token));
        }
        for (ListFormsPageOutput.FormMetadata record : values) {
            if (record.name.contains(key.reveal()) || record.token.contains(key.reveal()))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Jinshuju returned a connection credential");
        }
        if (next.contains(key.reveal()))
            return failed(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "Jinshuju returned a connection credential");
        return QueryAttempt.branch(
                "listed",
                new ListFormsPageOutput(page.total, page.count, values, next),
                Receipt.empty());
    }

    private static QueryAttempt<ListFormsPageOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid form response");
    }

    private static QueryAttempt<ListFormsPageOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListFormsPageOutput(0, 0, java.util.Collections.emptyList(), ""),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ListFormsPageOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
