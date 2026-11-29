// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.seventeentrack;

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

/** The SeventeenTrack shipment list query and its operation-specific Dex Step configuration. */
public final class ShipmentList {
    private static final String CONNECTOR = "seventeentrack";
    private static final String OPERATION = "listTrackedShipments";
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

    private ShipmentList() {}

    /** Select a 40-shipment page. Zero selects the first page. */
    public static final class ListTrackedShipmentsInput {
        /** One-based page number, through 100000. */
        public final long pageNumber;

        /** Restore the requested page number from Dex. */
        @JsonCreator
        public ListTrackedShipmentsInput(@JsonProperty("pageNumber") long pageNumber) {
            this.pageNumber = pageNumber;
        }
    }

    /** Concrete Dex Step input for the shipment list result. */
    public static final class ListTrackedShipmentsResult extends QueryResult<TrackedShipmentPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListTrackedShipmentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TrackedShipmentPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the shipment list query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListTrackedShipmentsInput,
                            TrackedShipmentPage,
                            ListTrackedShipmentsResult>
                    newListTrackedShipmentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListTrackedShipmentsInput, TrackedShipmentPage> operation,
                            ConnectionRef connection,
                            Function<I, ListTrackedShipmentsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("SeventeenTrack connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListTrackedShipmentsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListTrackedShipmentsOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "seventeentrack".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException(
                                        "SeventeenTrack connection is missing"));
        if (!"seventeentrack".equals(selected.getProvider()))
            throw new IllegalArgumentException("SeventeenTrack connection provider differs");
        long timeout = 15000000000L;
        String baseUrl = "https://api.17track.net";
        int limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid SeventeenTrack base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException(
                                "Invalid SeventeenTrack timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid SeventeenTrack response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException(
                            "Unknown SeventeenTrack configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("seventeentrack", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException(
                                        "Invalid SeventeenTrack credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new ListTrackedShipmentsOperation(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one shipment list using bounded responses and a redirect-safe transport. */
    public static final class ListTrackedShipmentsOperation
            implements Query<ListTrackedShipmentsInput, TrackedShipmentPage> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;

        /**
         * Bind a call-time key provider with the default fifteen-second timeout and one MiB
         * response limit.
         */
        public ListTrackedShipmentsOperation(CredentialProvider<SecretString> credentials) {
            this(
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                    1048576);
        }

        /** Bind a caller-owned transport and a positive response limit in bytes. */
        public ListTrackedShipmentsOperation(
                CredentialProvider<SecretString> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this(credentials, "https://api.17track.net", transport, maxResponseBytes);
        }

        /**
         * Use a trusted provider base URL with a caller-owned transport and a positive byte limit.
         */
        public ListTrackedShipmentsOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.endpoint =
                    ProviderHttp.validateBaseUrl(
                            baseUrl == null || baseUrl.isEmpty()
                                    ? "https://api.17track.net"
                                    : baseUrl);
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException(
                        "SeventeenTrack response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<TrackedShipmentPage> invoke(Call call, ListTrackedShipmentsInput input)
                throws InterruptedException {
            if (input.pageNumber < 0 || input.pageNumber > 100000)
                return failed(
                        "defect", FailureKind.VALIDATION, "17TRACK page number is out of range");
            long pageNumber = input.pageNumber == 0 ? 1 : input.pageNumber;
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed(
                        "defect", FailureKind.AUTHENTICATION, "Invalid SeventeenTrack API token");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("POST", endpoint + "/track/v2.4/gettracklist")
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/json")
                            .header("17token", key.reveal())
                            .body(
                                    ("{\"page_no\":" + pageNumber + "}")
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8))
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
                            "SeventeenTrack rejected the request");
                try {
                    return decodeShipments(body);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "SeventeenTrack response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(
                        FailureKind.AVAILABILITY, "SeventeenTrack request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/seventeentrack/operation-definitions.json";
        try (InputStream input = ShipmentList.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<TrackedShipmentPage> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT,
                    "SeventeenTrack rate limited the shipment list request",
                    delay);
        return retry(FailureKind.AVAILABILITY, "SeventeenTrack is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return !key.isEmpty()
                && key.length() <= 2048
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class ShipmentEnvelope {
        public Long code;
        public Pagination page;
        public ShipmentData data;
    }

    private static final class Pagination {
        @JsonProperty("data_total")
        public long total;

        @JsonProperty("page_size")
        public long size;

        @JsonProperty("page_no")
        public long number;
    }

    private static final class ShipmentData {
        public java.util.List<WireShipment> accepted;
        public java.util.List<JsonNode> errors;
    }

    private static final class WireShipment {
        public String number;
        public long carrier;

        @JsonProperty("package_status")
        public String packageStatus;

        @JsonProperty("tracking_status")
        public String trackingStatus;
    }

    private static QueryAttempt<TrackedShipmentPage> decodeShipments(byte[] body)
            throws IOException {
        ShipmentEnvelope envelope = JSON.readValue(body, ShipmentEnvelope.class);
        if (envelope == null || envelope.code == null) return invalid();
        ShipmentData data = envelope.data;
        if (envelope.code != 0 || (data != null && data.errors != null && !data.errors.isEmpty()))
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "17TRACK rejected the shipment query");
        Pagination page = envelope.page;
        if (data == null
                || data.accepted == null
                || page == null
                || data.accepted.size() > 40
                || page.number < 0
                || page.total < 0
                || page.size > 40) return invalid();
        java.util.List<TrackedShipment> shipments = new java.util.ArrayList<>(data.accepted.size());
        for (WireShipment row : data.accepted) {
            if (row == null || row.number == null || row.number.isEmpty() || row.carrier <= 0)
                return invalid();
            shipments.add(
                    new TrackedShipment(
                            row.number,
                            row.carrier,
                            row.packageStatus == null ? "" : row.packageStatus,
                            row.trackingStatus == null ? "" : row.trackingStatus));
        }
        return QueryAttempt.branch(
                "listed",
                new TrackedShipmentPage(page.number, page.total, shipments),
                Receipt.empty());
    }

    private static QueryAttempt<TrackedShipmentPage> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid shipment list response");
    }

    private static QueryAttempt<TrackedShipmentPage> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new TrackedShipmentPage(0, 0, java.util.Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<TrackedShipmentPage> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
