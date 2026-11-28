// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fiftyonetracking;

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

/**
 * The FiftyOneTracking shipment overview query and its operation-specific Dex Step configuration.
 */
public final class ShipmentOverview {
    private static final String CONNECTOR = "fiftyonetracking";
    private static final String OPERATION = "getShipmentStatusCounts";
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

    private ShipmentOverview() {}

    /** Empty input for the getShipmentStatusCounts query. */
    public static final class GetShipmentStatusCountsInput {
        @com.fasterxml.jackson.annotation.JsonValue
        private java.util.Map<String, Object> emptyObject() {
            return java.util.Collections.emptyMap();
        }
    }

    /** Concrete Dex Step input for the shipment overview result. */
    public static final class GetShipmentStatusCountsResult
            extends QueryResult<ShipmentStatusCounts> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetShipmentStatusCountsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ShipmentStatusCounts value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the shipment overview query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetShipmentStatusCountsInput,
                            ShipmentStatusCounts,
                            GetShipmentStatusCountsResult>
                    newGetShipmentStatusCountsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetShipmentStatusCountsInput, ShipmentStatusCounts> operation,
                            ConnectionRef connection,
                            Function<I, GetShipmentStatusCountsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("FiftyOneTracking connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetShipmentStatusCountsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static GetShipmentStatusCountsOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "fiftyonetracking".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException(
                                        "FiftyOneTracking connection is missing"));
        if (!"fiftyonetracking".equals(selected.getProvider()))
            throw new IllegalArgumentException("FiftyOneTracking connection provider differs");
        long timeout = 15000000000L;
        String baseUrl = "https://api.51tracking.com";
        int limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid FiftyOneTracking base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() <= 0)
                        throw new IllegalArgumentException(
                                "Invalid FiftyOneTracking timeout setting");
                    timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException(
                                "Invalid FiftyOneTracking response limit");
                    limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException(
                            "Unknown FiftyOneTracking configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("fiftyonetracking", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException(
                                        "Invalid FiftyOneTracking credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new GetShipmentStatusCountsOperation(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one shipment overview using bounded responses and a redirect-safe transport. */
    public static final class GetShipmentStatusCountsOperation
            implements Query<GetShipmentStatusCountsInput, ShipmentStatusCounts> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;

        /**
         * Bind a call-time key provider with the default fifteen-second timeout and one MiB
         * response limit.
         */
        public GetShipmentStatusCountsOperation(CredentialProvider<SecretString> credentials) {
            this(
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                    1048576);
        }

        /** Bind a caller-owned transport and a positive response limit in bytes. */
        public GetShipmentStatusCountsOperation(
                CredentialProvider<SecretString> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this(credentials, "https://api.51tracking.com", transport, maxResponseBytes);
        }

        /**
         * Use a trusted provider base URL with a caller-owned transport and a positive byte limit.
         */
        public GetShipmentStatusCountsOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.endpoint =
                    ProviderHttp.validateBaseUrl(
                            baseUrl == null || baseUrl.isEmpty()
                                    ? "https://api.51tracking.com"
                                    : baseUrl);
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException(
                        "FiftyOneTracking response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ShipmentStatusCounts> invoke(
                Call call, GetShipmentStatusCountsInput input) throws InterruptedException {
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed(
                        "defect", FailureKind.AUTHENTICATION, "Invalid FiftyOneTracking API token");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("GET", endpoint + "/v3/trackings/status")
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/json")
                            .header("Tracking-Api-Key", key.reveal())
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
                            "FiftyOneTracking rejected the request");
                try {
                    return decodeCounts(body);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "FiftyOneTracking response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(
                        FailureKind.AVAILABILITY, "FiftyOneTracking request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/fiftyonetracking/operation-definitions.json";
        try (InputStream input = ShipmentOverview.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ShipmentStatusCounts> classifyStatus(
            ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT,
                    "FiftyOneTracking rate limited the shipment overview request",
                    delay);
        return retry(
                FailureKind.AVAILABILITY, "FiftyOneTracking is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return !key.isEmpty()
                && key.length() <= 2048
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class CountEnvelope {
        public Long code;
        public StatusCounts data;
    }

    private static final class StatusCounts {
        @JsonProperty("pending")
        public Long pending;

        @JsonProperty("notfound")
        public Long notFound;

        @JsonProperty("transit")
        public Long inTransit;

        @JsonProperty("pickup")
        public Long pickup;

        @JsonProperty("delivered")
        public Long delivered;

        @JsonProperty("expired")
        public Long expired;

        @JsonProperty("undelivered")
        public Long undelivered;

        @JsonProperty("exception")
        public Long exception;
    }

    private static QueryAttempt<ShipmentStatusCounts> decodeCounts(byte[] body) throws IOException {
        CountEnvelope envelope = JSON.readValue(body, CountEnvelope.class);
        if (envelope == null || envelope.code == null) return invalid();
        if (envelope.code != 200)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "51Tracking rejected the status query");
        StatusCounts counts = envelope.data;
        if (counts == null
                || counts.pending == null
                || counts.pending < 0
                || counts.notFound == null
                || counts.notFound < 0
                || counts.inTransit == null
                || counts.inTransit < 0
                || counts.pickup == null
                || counts.pickup < 0
                || counts.delivered == null
                || counts.delivered < 0
                || counts.expired == null
                || counts.expired < 0
                || counts.undelivered == null
                || counts.undelivered < 0
                || counts.exception == null
                || counts.exception < 0) return invalid();
        return QueryAttempt.branch(
                "counted",
                new ShipmentStatusCounts(
                        counts.pending,
                        counts.notFound,
                        counts.inTransit,
                        counts.pickup,
                        counts.delivered,
                        counts.expired,
                        counts.undelivered,
                        counts.exception),
                Receipt.empty());
    }

    private static QueryAttempt<ShipmentStatusCounts> invalid() {
        return failed(
                "invalidResponse", FailureKind.PROTOCOL, "Invalid shipment overview response");
    }

    private static QueryAttempt<ShipmentStatusCounts> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ShipmentStatusCounts(0, 0, 0, 0, 0, 0, 0, 0),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ShipmentStatusCounts> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
