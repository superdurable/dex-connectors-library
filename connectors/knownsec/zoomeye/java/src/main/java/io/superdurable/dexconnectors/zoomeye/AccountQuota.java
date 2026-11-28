// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zoomeye;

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

/** The ZoomEye account quota query and its operation-specific Dex Step configuration. */
public final class AccountQuota {
    private static final String CONNECTOR = "zoomeye";
    private static final String OPERATION = "getAccountQuota";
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

    private AccountQuota() {}

    /** Empty input for the getAccountQuota query. */
    public static final class GetAccountQuotaInput {
        @com.fasterxml.jackson.annotation.JsonValue
        private java.util.Map<String, Object> emptyObject() {
            return java.util.Collections.emptyMap();
        }
    }

    /** Concrete Dex Step input for the account quota result. */
    public static final class GetAccountQuotaResult extends QueryResult<GetAccountQuotaOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetAccountQuotaResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetAccountQuotaOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the account quota query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetAccountQuotaInput, GetAccountQuotaOutput, GetAccountQuotaResult>
                    newGetAccountQuotaStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetAccountQuotaInput, GetAccountQuotaOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetAccountQuotaInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("ZoomEye connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetAccountQuotaResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static GetAccountQuotaOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "zoomeye".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("ZoomEye connection is missing"));
        if (!"zoomeye".equals(selected.getProvider()))
            throw new IllegalArgumentException("ZoomEye connection provider differs");
        long timeout = 10000000000L;
        String baseUrl = "https://api.zoomeye.ai";
        int limit = 65536;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid ZoomEye base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid ZoomEye timeout setting");
                    if (value.longValue() > 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid ZoomEye response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown ZoomEye configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("zoomeye", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid ZoomEye credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new GetAccountQuotaOperation(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one account quota using bounded responses and a redirect-safe transport. */
    public static final class GetAccountQuotaOperation
            implements Query<GetAccountQuotaInput, GetAccountQuotaOutput> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;

        /**
         * Bind a call-time key provider with the default ten-second timeout and 64 KiB response
         * limit.
         */
        public GetAccountQuotaOperation(CredentialProvider<SecretString> credentials) {
            this(
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                    65536);
        }

        /** Bind a caller-owned transport and a positive response limit in bytes. */
        public GetAccountQuotaOperation(
                CredentialProvider<SecretString> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this(credentials, "https://api.zoomeye.ai", transport, maxResponseBytes);
        }

        /**
         * Use a trusted provider base URL with a caller-owned transport and a positive byte limit.
         */
        public GetAccountQuotaOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.endpoint =
                    ProviderHttp.validateBaseUrl(
                            baseUrl == null || baseUrl.isEmpty()
                                    ? "https://api.zoomeye.ai"
                                    : baseUrl);
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("ZoomEye response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<GetAccountQuotaOutput> invoke(Call call, GetAccountQuotaInput input)
                throws InterruptedException {
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid ZoomEye API key");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("POST", endpoint + "/v2/userinfo")
                            .header("Api-Key", key.reveal())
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
                                            : FailureKind.PROVIDER_REJECTION,
                            "ZoomEye rejected the request");
                try {
                    return decodeQuota(body);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "ZoomEye response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "ZoomEye request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/knownsec/zoomeye/operation-definitions.json";
        try (InputStream input = AccountQuota.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<GetAccountQuotaOutput> classifyStatus(
            ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT,
                    "ZoomEye rate limited the account quota request",
                    delay);
        return retry(FailureKind.AVAILABILITY, "ZoomEye is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return !key.isEmpty()
                && key.length() <= 512
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class AccountEnvelope {
        public Long code;
        public AccountData data;
    }

    private static final class AccountData {
        public Subscription subscription;
    }

    private static final class Subscription {
        public String plan;
        public String points;

        @JsonProperty("zoomeye_points")
        public String zoomeyePoints;
    }

    private static boolean hasDecimalPoints(String points) {
        return points != null
                && !points.isEmpty()
                && points.length() <= 30
                && points.chars().allMatch(c -> c >= '0' && c <= '9');
    }

    private static QueryAttempt<GetAccountQuotaOutput> decodeQuota(byte[] body) throws IOException {
        AccountEnvelope envelope =
                JSON.readValue(
                        new String(body, java.nio.charset.StandardCharsets.UTF_8),
                        AccountEnvelope.class);
        if (envelope == null || envelope.code == null) return invalid();
        if (envelope.code != 60000)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "ZoomEye rejected the account request");
        Subscription subscription = envelope.data == null ? null : envelope.data.subscription;
        if (subscription == null
                || subscription.plan == null
                || subscription.plan.isEmpty()
                || !hasDecimalPoints(subscription.points)
                || !hasDecimalPoints(subscription.zoomeyePoints)) return invalid();
        return QueryAttempt.branch(
                "fetched",
                new GetAccountQuotaOutput(
                        subscription.plan, subscription.points, subscription.zoomeyePoints),
                Receipt.empty());
    }

    private static QueryAttempt<GetAccountQuotaOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid account quota response");
    }

    private static QueryAttempt<GetAccountQuotaOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetAccountQuotaOutput("", "", ""),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<GetAccountQuotaOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
