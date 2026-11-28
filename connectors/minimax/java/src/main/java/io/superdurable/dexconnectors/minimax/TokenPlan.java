// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.minimax;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.io.InputStream;
import java.time.Instant;
import java.time.Duration;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.function.Function;

/** The MiniMax Token Plan usage query and its operation-specific Dex Step configuration. */
public final class TokenPlan {
    private static final String CONNECTOR = "minimax";
    private static final String OPERATION = "getTokenPlanRemains";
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

    private TokenPlan() {}

    /** Empty input for the getTokenPlanRemains query. */
    public static final class GetTokenPlanRemainsInput {
        @com.fasterxml.jackson.annotation.JsonValue
        private java.util.Map<String, Object> emptyObject() {
            return java.util.Collections.emptyMap();
        }
    }

    /** Concrete Dex Step input for the Token Plan usage result. */
    public static final class GetTokenPlanRemainsResult
            extends QueryResult<GetTokenPlanRemainsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetTokenPlanRemainsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetTokenPlanRemainsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the Token Plan usage query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetTokenPlanRemainsInput,
                            GetTokenPlanRemainsOutput,
                            GetTokenPlanRemainsResult>
                    newGetTokenPlanRemainsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetTokenPlanRemainsInput, GetTokenPlanRemainsOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetTokenPlanRemainsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("MiniMax connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTokenPlanRemainsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static GetTokenPlanRemainsOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "minimax".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("MiniMax connection is missing"));
        if (!"minimax".equals(selected.getProvider()))
            throw new IllegalArgumentException("MiniMax connection provider differs");
        long timeout = 10000000000L;
        String baseUrl = "https://www.minimaxi.com";
        int limit = 262144;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid MiniMax base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid MiniMax timeout setting");
                    if (value.longValue() > 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid MiniMax response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown MiniMax configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("minimax", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid MiniMax credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new GetTokenPlanRemainsOperation(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one Token Plan usage using bounded responses and a redirect-safe transport. */
    public static final class GetTokenPlanRemainsOperation
            implements Query<GetTokenPlanRemainsInput, GetTokenPlanRemainsOutput> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;

        /**
         * Bind a call-time key provider with the default 10-second timeout and 256 KiB response
         * limit.
         */
        public GetTokenPlanRemainsOperation(CredentialProvider<SecretString> credentials) {
            this(
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                    262144);
        }

        /** Bind a caller-owned transport and a positive response limit in bytes. */
        public GetTokenPlanRemainsOperation(
                CredentialProvider<SecretString> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this(credentials, "https://www.minimaxi.com", transport, maxResponseBytes);
        }

        /**
         * Use a trusted provider base URL with a caller-owned transport and a positive byte limit.
         */
        public GetTokenPlanRemainsOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.endpoint =
                    ProviderHttp.validateBaseUrl(
                            baseUrl == null || baseUrl.isEmpty()
                                    ? "https://www.minimaxi.com"
                                    : baseUrl);
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("MiniMax response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<GetTokenPlanRemainsOutput> invoke(
                Call call, GetTokenPlanRemainsInput input) throws InterruptedException {
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed(
                        "defect", FailureKind.AUTHENTICATION, "Invalid MiniMax Token Plan API key");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("GET", endpoint + "/v1/token_plan/remains")
                            .header("Authorization", "Bearer " + key.reveal())
                            .header("Accept", "application/json")
                            .build();
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(status, delay);
                if (status != 200)
                    return failed(
                            "providerRejected",
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION,
                            "MiniMax rejected the request");
                byte[] body = response.readBoundedBody(maxResponseBytes);
                try {
                    return decodePlan(body, delay);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "MiniMax response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "MiniMax request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/minimax/operation-definitions.json";
        try (InputStream input = TokenPlan.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<GetTokenPlanRemainsOutput> classifyStatus(
            int status, Duration delay) {
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT,
                    "MiniMax rate limited the Token Plan usage request",
                    delay);
        return retry(FailureKind.AVAILABILITY, "MiniMax is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return !key.isEmpty()
                && key.length() <= 512
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class PlanEnvelope {
        @JsonProperty("base_resp")
        public BaseResponse status;

        @JsonProperty("model_remains")
        public java.util.List<WireGroup> groups;
    }

    private static final class BaseResponse {
        @JsonProperty("status_code")
        public Long code;
    }

    private static final class WireGroup {
        @JsonProperty("model_name")
        public String modelName;

        @JsonProperty("current_interval_remaining_percent")
        public Double intervalRemainingPercent;

        @JsonProperty("current_weekly_remaining_percent")
        public Double weeklyRemainingPercent;

        @JsonProperty("end_time")
        public Long intervalResetAtMillis;

        @JsonProperty("weekly_end_time")
        public Long weeklyResetAtMillis;

        @JsonProperty("current_interval_status")
        public Long intervalStatus;

        @JsonProperty("current_weekly_status")
        public Long weeklyStatus;
    }

    private static boolean validPercentage(Double value) {
        return value == null || value >= 0 && value <= 1000;
    }

    private static QueryAttempt<GetTokenPlanRemainsOutput> decodePlan(byte[] body, Duration delay)
            throws IOException {
        PlanEnvelope envelope =
                JSON.readValue(
                        new String(body, java.nio.charset.StandardCharsets.UTF_8),
                        PlanEnvelope.class);
        if (envelope == null || envelope.status == null || envelope.status.code == null)
            return invalid();
        long code = envelope.status.code;
        if (code == 1002 || code == 1039)
            return retry(FailureKind.RATE_LIMIT, "MiniMax rate limited the plan query", delay);
        if (code != 0)
            return failed(
                    "providerRejected",
                    code == 1004
                            ? FailureKind.AUTHENTICATION
                            : code == 1008
                                    ? FailureKind.QUOTA_EXHAUSTED
                                    : FailureKind.PROVIDER_REJECTION,
                    "MiniMax rejected the plan query");
        if (envelope.groups == null || envelope.groups.size() > 1000) return invalid();
        java.util.Set<String> seen = new java.util.HashSet<>();
        java.util.List<TokenPlanModelGroup> result =
                new java.util.ArrayList<>(envelope.groups.size());
        for (WireGroup group : envelope.groups) {
            if (group == null
                    || group.modelName == null
                    || group.modelName.isEmpty()
                    || group.modelName.getBytes(java.nio.charset.StandardCharsets.UTF_8).length
                            > 256
                    || !seen.add(group.modelName)) return invalid();
            long interval = group.intervalResetAtMillis == null ? 0 : group.intervalResetAtMillis;
            long weekly = group.weeklyResetAtMillis == null ? 0 : group.weeklyResetAtMillis;
            if (interval < 0
                    || weekly < 0
                    || !validPercentage(group.intervalRemainingPercent)
                    || !validPercentage(group.weeklyRemainingPercent)) return invalid();
            result.add(
                    new TokenPlanModelGroup(
                            group.modelName,
                            group.intervalRemainingPercent,
                            group.weeklyRemainingPercent,
                            interval,
                            weekly,
                            group.intervalStatus,
                            group.weeklyStatus));
        }
        return QueryAttempt.branch(
                "fetched", new GetTokenPlanRemainsOutput(result), Receipt.empty());
    }

    private static QueryAttempt<GetTokenPlanRemainsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid Token Plan usage response");
    }

    private static QueryAttempt<GetTokenPlanRemainsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetTokenPlanRemainsOutput(java.util.Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<GetTokenPlanRemainsOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
