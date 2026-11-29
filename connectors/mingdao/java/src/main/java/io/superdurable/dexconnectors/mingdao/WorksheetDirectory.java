// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mingdao;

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

/** The Mingdao worksheet query and its operation-specific Dex Step configuration. */
public final class WorksheetDirectory {
    private static final String CONNECTOR = "mingdao";
    private static final String OPERATION = "listWorksheets";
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

    private WorksheetDirectory() {}

    /** The paired Mingdao application credentials for one request. */
    public static final class Credentials {
        /** Application key from the connection. */
        public final SecretString appKey;

        /** Matching application sign from the connection. */
        public final SecretString sign;

        /** Bind the application key and matching sign. */
        public Credentials(SecretString appKey, SecretString sign) {
            this.appKey = Objects.requireNonNull(appKey);
            this.sign = Objects.requireNonNull(sign);
        }
    }

    /** Empty input for the listWorksheets query. */
    public static final class ListWorksheetsInput {
        @com.fasterxml.jackson.annotation.JsonValue
        private java.util.Map<String, Object> emptyObject() {
            return java.util.Collections.emptyMap();
        }
    }

    /** Concrete Dex Step input for a worksheet result. */
    public static final class ListWorksheetsResult extends QueryResult<ListWorksheetsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListWorksheetsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListWorksheetsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the worksheet query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListWorksheetsInput, ListWorksheetsOutput, ListWorksheetsResult>
                    newListWorksheetsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListWorksheetsInput, ListWorksheetsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListWorksheetsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Mingdao connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListWorksheetsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListWorksheetsOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "mingdao".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Mingdao connection is missing"));
        if (!"mingdao".equals(selected.getProvider()))
            throw new IllegalArgumentException("Mingdao connection provider differs");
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
                        throw new IllegalArgumentException("Invalid Mingdao timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isNull()) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Mingdao response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Mingdao configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("mingdao", connectionName),
                        material -> {
                            JsonNode key = material.get("app_key"), sign = material.get("sign");
                            if (material.size() != 2
                                    || key == null
                                    || !key.isTextual()
                                    || sign == null
                                    || !sign.isTextual())
                                throw new IllegalArgumentException("Invalid Mingdao credentials");
                            return new Credentials(
                                    new SecretString(key.textValue()),
                                    new SecretString(sign.textValue()));
                        },
                        null);
        return new ListWorksheetsOperation(
                provider,
                new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one worksheet list using bounded responses and a redirect-safe transport. */
    public static final class ListWorksheetsOperation
            implements Query<ListWorksheetsInput, ListWorksheetsOutput> {
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
        private static final String ENDPOINT = "https://api.mingdao.com/v3/app/worksheets/list";
        private final int maxResponseBytes;

        /** Use the fixed provider endpoint with the manifest timeout and response limit. */
        public ListWorksheetsOperation(CredentialProvider<Credentials> credentials) {
            this(
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                    1 << 20);
        }

        /**
         * Bind the credential provider, caller-owned transport and maximum response size in bytes.
         */
        public ListWorksheetsOperation(
                CredentialProvider<Credentials> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0 || maxResponseBytes > (16 << 20)) {
                throw new IllegalArgumentException("Mingdao response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ListWorksheetsOutput> invoke(Call call, ListWorksheetsInput input)
                throws InterruptedException {
            Credentials key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | RuntimeException error) {
                key = null;
            }
            if (key == null || !validKey(key.appKey.reveal()) || !validKey(key.sign.reveal()))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Invalid Mingdao application credentials");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("POST", ENDPOINT)
                            .header("Accept", "application/json")
                            .header("Hap-Appkey", key.appKey.reveal())
                            .header("Hap-Sign", key.sign.reveal())
                            .header("Content-Type", "application/json")
                            .body(
                                    "{\"responseFormat\":\"json\"}"
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8))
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
                            "Mingdao rejected the request");
                byte[] body = response.readBoundedBody(maxResponseBytes);
                try {
                    return decodeWorksheets(body, key);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Mingdao response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "Mingdao request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/mingdao/operation-definitions.json";
        try (InputStream input = WorksheetDirectory.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ListWorksheetsOutput> classifyStatus(
            ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, "Mingdao rate limited the worksheet list", delay);
        return retry(FailureKind.AVAILABILITY, "Mingdao is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return key.length() > 0
                && key.length() <= 1024
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class DirectoryResponse {
        public Boolean success;

        @com.fasterxml.jackson.annotation.JsonProperty("error_code")
        public Long errorCode;

        public WireItem[] data;
    }

    private static final class WireItem {
        public String id, name;
    }

    private static QueryAttempt<ListWorksheetsOutput> decodeWorksheets(byte[] body, Credentials key)
            throws IOException {
        DirectoryResponse page = JSON.readValue(body, DirectoryResponse.class);
        if (page == null) return invalid();
        if (page.success == null) return invalid();
        if (!page.success) {
            if (Long.valueOf(51).equals(page.errorCode)
                    || Long.valueOf(90000).equals(page.errorCode))
                return retry(
                        FailureKind.RATE_LIMIT,
                        "Mingdao rate limited the worksheet list",
                        Duration.ZERO);
            if (Long.valueOf(99999).equals(page.errorCode))
                return retry(
                        FailureKind.AVAILABILITY,
                        "Mingdao worksheet list temporarily unavailable",
                        Duration.ZERO);
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Mingdao rejected the worksheet list");
        }
        if (page.errorCode != null && page.errorCode != 1L) return invalid();
        if (page.data == null) return invalid();
        java.util.List<ListWorksheetsOutput.Worksheet> values =
                new java.util.ArrayList<>(page.data.length);
        for (WireItem record : page.data) {
            if (record == null
                    || record.id == null
                    || record.id.isEmpty()
                    || record.name == null
                    || record.name.isEmpty()) return invalid();
            values.add(new ListWorksheetsOutput.Worksheet(record.id, record.name));
        }
        for (ListWorksheetsOutput.Worksheet record : values) {
            if (record.id.contains(key.appKey.reveal())
                    || record.id.contains(key.sign.reveal())
                    || record.name.contains(key.appKey.reveal())
                    || record.name.contains(key.sign.reveal()))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Mingdao returned a connection credential");
        }
        return QueryAttempt.branch("listed", new ListWorksheetsOutput(values), Receipt.empty());
    }

    private static QueryAttempt<ListWorksheetsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid worksheet response");
    }

    private static QueryAttempt<ListWorksheetsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListWorksheetsOutput(java.util.Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ListWorksheetsOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
