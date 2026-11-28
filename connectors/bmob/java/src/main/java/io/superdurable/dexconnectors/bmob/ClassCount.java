// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bmob;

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

/** The Bmob class count query and its operation-specific Dex Step configuration. */
public final class ClassCount {
    private static final String CONNECTOR = "bmob";
    private static final String OPERATION = "countClassObjects";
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

    private ClassCount() {}

    /** Select a case-sensitive Bmob class from the application Data console. */
    public static final class CountClassObjectsInput {
        /** ASCII class name starting with a letter, up to 128 characters. */
        public final String className;

        /** Select the class whose objects should be counted. */
        @JsonCreator
        public CountClassObjectsInput(@JsonProperty("className") String className) {
            this.className = className;
        }
    }

    /** Both Bmob header credentials are resolved for each query attempt. */
    public static final class Credentials {
        /** Application ID from the selected Bmob application. */
        public final SecretString applicationId;

        /** REST API key for the same application. */
        public final SecretString restApiKey;

        /** Pair the application ID and REST API key without revealing either value. */
        public Credentials(SecretString applicationId, SecretString restApiKey) {
            this.applicationId = Objects.requireNonNull(applicationId);
            this.restApiKey = Objects.requireNonNull(restApiKey);
        }
    }

    /** Concrete Dex Step input for the class count result. */
    public static final class CountClassObjectsResult extends QueryResult<CountClassObjectsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CountClassObjectsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CountClassObjectsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the class count query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            CountClassObjectsInput,
                            CountClassObjectsOutput,
                            CountClassObjectsResult>
                    newCountClassObjectsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<CountClassObjectsInput, CountClassObjectsOutput> operation,
                            ConnectionRef connection,
                            Function<I, CountClassObjectsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Bmob connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CountClassObjectsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static CountClassObjectsOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "bmob".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Bmob connection is missing"));
        if (!"bmob".equals(selected.getProvider()))
            throw new IllegalArgumentException("Bmob connection provider differs");
        long timeout = 10000000000L;
        String baseUrl = "";
        int limit = 65536;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Bmob base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() <= 0)
                        throw new IllegalArgumentException("Invalid Bmob timeout setting");
                    timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Bmob response limit");
                    limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Bmob configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("bmob", connectionName),
                        material -> {
                            JsonNode app = material.path("application_id"),
                                    rest = material.path("rest_api_key");
                            if (material.size() != 2 || !app.isTextual() || !rest.isTextual())
                                throw new IllegalArgumentException("Invalid Bmob credentials");
                            return new Credentials(
                                    new SecretString(app.textValue()),
                                    new SecretString(rest.textValue()));
                        },
                        null);
        return new CountClassObjectsOperation(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one class count using bounded responses and a redirect-safe transport. */
    public static final class CountClassObjectsOperation
            implements Query<CountClassObjectsInput, CountClassObjectsOutput> {
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;

        /**
         * Use the required application API origin with a ten-second timeout and 64 KiB response
         * limit.
         */
        public CountClassObjectsOperation(
                CredentialProvider<Credentials> credentials, String baseUrl) {
            this(
                    credentials,
                    baseUrl,
                    new ProviderHttpClient(
                            Duration.ofSeconds(10),
                            ProviderHttp.validateBaseUrl(baseUrl).startsWith("http://")
                                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                    : AddressPolicy.PUBLIC_HTTPS),
                    65536);
        }

        /**
         * Use a trusted provider base URL with a caller-owned transport and a positive byte limit.
         */
        public CountClassObjectsOperation(
                CredentialProvider<Credentials> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.endpoint = ProviderHttp.validateBaseUrl(baseUrl);
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("Bmob response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<CountClassObjectsOutput> invoke(Call call, CountClassObjectsInput input)
                throws InterruptedException {
            if (input == null
                    || input.className == null
                    || !input.className.matches("[A-Za-z][A-Za-z0-9_]{0,127}"))
                return failed("defect", FailureKind.VALIDATION, "Invalid Bmob class name");
            Credentials key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null
                    || !validKey(key.applicationId.reveal())
                    || !validKey(key.restApiKey.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid Bmob credentials");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder(
                                    "GET",
                                    endpoint + "/1/classes/" + input.className + "?count=1&limit=0")
                            .header("Accept", "application/json")
                            .header("X-Bmob-Application-Id", key.applicationId.reveal())
                            .header("X-Bmob-Rest-Api-Key", key.restApiKey.reveal())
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
                                            : (status == 400 || status == 404)
                                                    ? FailureKind.VALIDATION
                                                    : FailureKind.PROVIDER_REJECTION,
                            "Bmob rejected the request");
                try {
                    return decodeCounts(body);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Bmob response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "Bmob request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/bmob/operation-definitions.json";
        try (InputStream input = ClassCount.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<CountClassObjectsOutput> classifyStatus(
            ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT, "Bmob rate limited the class count request", delay);
        return retry(FailureKind.AVAILABILITY, "Bmob is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return !key.isEmpty()
                && key.length() <= 512
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class CountEnvelope {
        public Long count;
        public JsonNode[] results;
    }

    private static QueryAttempt<CountClassObjectsOutput> decodeCounts(byte[] body)
            throws IOException {
        CountEnvelope page = JSON.readValue(body, CountEnvelope.class);
        if (page == null
                || page.count == null
                || page.count < 0
                || page.results == null
                || page.results.length != 0) return invalid();
        return QueryAttempt.branch(
                "counted", new CountClassObjectsOutput(page.count), Receipt.empty());
    }

    private static QueryAttempt<CountClassObjectsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid class count response");
    }

    private static QueryAttempt<CountClassObjectsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new CountClassObjectsOutput(0),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<CountClassObjectsOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
