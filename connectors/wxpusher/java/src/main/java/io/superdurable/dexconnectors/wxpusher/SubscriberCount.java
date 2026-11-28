// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wxpusher;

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

/** The WxPusher subscription count query and its operation-specific Dex Step configuration. */
public final class SubscriberCount {
    private static final String CONNECTOR = "wxpusher";
    private static final String OPERATION = "getSubscriberCount";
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

    private SubscriberCount() {}

    /** Empty input for the getSubscriberCount query. */
    public static final class GetSubscriberCountInput {
        @com.fasterxml.jackson.annotation.JsonValue
        private java.util.Map<String, Object> emptyObject() {
            return java.util.Collections.emptyMap();
        }
    }

    /** Concrete Dex Step input for the subscription count result. */
    public static final class GetSubscriberCountResult extends QueryResult<SubscriberCountResult> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetSubscriberCountResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SubscriberCountResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the subscription count query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetSubscriberCountInput,
                            SubscriberCountResult,
                            GetSubscriberCountResult>
                    newGetSubscriberCountStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetSubscriberCountInput, SubscriberCountResult> operation,
                            ConnectionRef connection,
                            Function<I, GetSubscriberCountInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("WxPusher connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetSubscriberCountResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static GetSubscriberCountOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "wxpusher".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("WxPusher connection is missing"));
        if (!"wxpusher".equals(selected.getProvider()))
            throw new IllegalArgumentException("WxPusher connection provider differs");
        long timeout = 15000000000L;
        String baseUrl = "https://wxpusher.zjiecode.com";
        int limit = 65536;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid WxPusher base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() <= 0)
                        throw new IllegalArgumentException("Invalid WxPusher timeout setting");
                    timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid WxPusher response limit");
                    limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown WxPusher configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("wxpusher", connectionName),
                        material -> {
                            JsonNode token = material.get("app_token");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid WxPusher credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new GetSubscriberCountOperation(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one subscription count using bounded responses and a redirect-safe transport. */
    public static final class GetSubscriberCountOperation
            implements Query<GetSubscriberCountInput, SubscriberCountResult> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;

        /**
         * Bind a call-time key provider with the default fifteen-second timeout and 64 KiB response
         * limit.
         */
        public GetSubscriberCountOperation(CredentialProvider<SecretString> credentials) {
            this(
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                    65536);
        }

        /** Bind a caller-owned transport and a positive response limit in bytes. */
        public GetSubscriberCountOperation(
                CredentialProvider<SecretString> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this(credentials, "https://wxpusher.zjiecode.com", transport, maxResponseBytes);
        }

        /**
         * Use a trusted provider base URL with a caller-owned transport and a positive byte limit.
         */
        public GetSubscriberCountOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.endpoint =
                    ProviderHttp.validateBaseUrl(
                            baseUrl == null || baseUrl.isEmpty()
                                    ? "https://wxpusher.zjiecode.com"
                                    : baseUrl);
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("WxPusher response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<SubscriberCountResult> invoke(Call call, GetSubscriberCountInput input)
                throws InterruptedException {
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid WxPusher API token");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder(
                                    "GET",
                                    endpoint
                                            + "/api/fun/wxuser/v2?appToken="
                                            + escapeToken(key.reveal())
                                            + "&page=1&pageSize=1")
                            .header("Accept", "application/json")
                            .build();
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(response);
                byte[] body = response.readBoundedBody(maxResponseBytes);
                if (status != 200)
                    return failed(
                            "providerRejected",
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : (status == 400 || status == 404 || status == 412)
                                                    ? FailureKind.VALIDATION
                                                    : FailureKind.PROVIDER_REJECTION,
                            "WxPusher rejected the request");
                try {
                    return decodeUsage(body);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "WxPusher response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "WxPusher request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/wxpusher/operation-definitions.json";
        try (InputStream input = SubscriberCount.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<SubscriberCountResult> classifyStatus(
            ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT,
                    "WxPusher rate limited the subscription count request",
                    delay);
        return retry(FailureKind.AVAILABILITY, "WxPusher is temporarily unavailable", delay);
    }

    private static String escapeToken(String token) {
        try {
            return java.net.URLEncoder.encode(token, "UTF-8")
                    .replace("*", "%2A")
                    .replace("%7E", "~");
        } catch (java.io.UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }

    private static boolean validKey(String key) {
        return key.startsWith("AT_")
                && key.length() <= 256
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class CountEnvelope {
        public Long code;
        public Boolean success;
        public Page data;
    }

    private static final class Page {
        public Long total, page, pageSize;
        public JsonNode records;
    }

    private static QueryAttempt<SubscriberCountResult> decodeUsage(byte[] body) throws IOException {
        CountEnvelope envelope = JSON.readValue(body, CountEnvelope.class);
        if (envelope == null || envelope.code == null) return invalid();
        if (envelope.code != 1000)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "WxPusher rejected the subscriber query");
        Page data = envelope.data;
        if (!Boolean.TRUE.equals(envelope.success)
                || data == null
                || data.total == null
                || data.total < 0
                || !Long.valueOf(1).equals(data.page)
                || !Long.valueOf(1).equals(data.pageSize)
                || data.records == null) return invalid();
        return QueryAttempt.branch(
                "counted", new SubscriberCountResult(data.total), Receipt.empty());
    }

    private static QueryAttempt<SubscriberCountResult> invalid() {
        return failed(
                "invalidResponse", FailureKind.PROTOCOL, "Invalid subscription count response");
    }

    private static QueryAttempt<SubscriberCountResult> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new SubscriberCountResult(0),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<SubscriberCountResult> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
