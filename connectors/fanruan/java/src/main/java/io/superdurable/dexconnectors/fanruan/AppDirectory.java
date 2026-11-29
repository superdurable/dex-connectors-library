// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fanruan;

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

/** The Jiandaoyun app query and its operation-specific Dex Step configuration. */
public final class AppDirectory {
    private static final String CONNECTOR = "fanruan";
    private static final String OPERATION = "listAppsPage";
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

    private AppDirectory() {}

    /** Select one page of apps. */
    public static final class ListAppsPageInput {
        /** Number of applications to skip. */
        public final long skip;

        /** Page size, from one to 100. Zero selects 100. */
        public final long limit;

        /** Restore the ListAppsPageInput fields from the Dex payload. */
        @JsonCreator
        public ListAppsPageInput(
                @JsonProperty("skip") long skip, @JsonProperty("limit") long limit) {
            this.skip = skip;
            this.limit = limit;
        }
    }

    /** Concrete Dex Step input for an app result. */
    public static final class ListAppsPageResult extends QueryResult<ListAppsPageOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListAppsPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListAppsPageOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the app query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListAppsPageInput, ListAppsPageOutput, ListAppsPageResult>
                    newListAppsPageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListAppsPageInput, ListAppsPageOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListAppsPageInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Jiandaoyun connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListAppsPageResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListAppsPageOperation fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "fanruan".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Jiandaoyun connection is missing"));
        if (!"fanruan".equals(selected.getProvider()))
            throw new IllegalArgumentException("Jiandaoyun connection provider differs");
        long timeout = 10000000000L;
        int limit = 1 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Jiandaoyun timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Jiandaoyun response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Jiandaoyun configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("fanruan", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException(
                                        "Invalid Jiandaoyun credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new ListAppsPageOperation(
                provider,
                new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one app list using bounded responses and a redirect-safe transport. */
    public static final class ListAppsPageOperation
            implements Query<ListAppsPageInput, ListAppsPageOutput> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private static final String ENDPOINT = "https://api.jiandaoyun.com/api/v5/app/list";
        private final int maxResponseBytes;

        /** Use the fixed provider endpoint with the manifest timeout and response limit. */
        public ListAppsPageOperation(CredentialProvider<SecretString> credentials) {
            this(
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                    1 << 20);
        }

        /**
         * Bind the credential provider, caller-owned transport and maximum response size in bytes.
         */
        public ListAppsPageOperation(
                CredentialProvider<SecretString> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0 || maxResponseBytes > (16 << 20)) {
                throw new IllegalArgumentException("Jiandaoyun response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ListAppsPageOutput> invoke(Call call, ListAppsPageInput input)
                throws InterruptedException {
            long limit = input.limit == 0 ? 100 : input.limit;
            if (input.skip < 0 || input.skip > Long.MAX_VALUE - 100 || limit < 1 || limit > 100)
                return failed("defect", FailureKind.VALIDATION, "Invalid Jiandaoyun pagination");
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid Jiandaoyun API token");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("POST", ENDPOINT)
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/json")
                            .header("Authorization", "Bearer " + key.reveal())
                            .body(
                                    ("{\"limit\":" + limit + ",\"skip\":" + input.skip + "}")
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8))
                            .build();
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(response);
                byte[] body = response.readBoundedBody(maxResponseBytes);
                if (status == 400 && rateLimited(body))
                    return retry(
                            FailureKind.RATE_LIMIT,
                            "Jiandaoyun rate limited the app list",
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now()));
                if (status != 200)
                    return failed(
                            "providerRejected",
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION,
                            "Jiandaoyun rejected the request");

                try {
                    return decodePage(body, input.skip, limit);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Jiandaoyun response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "Jiandaoyun request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/fanruan/operation-definitions.json";
        try (InputStream input = AppDirectory.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ListAppsPageOutput> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, "Jiandaoyun rate limited the page request", delay);
        return retry(FailureKind.AVAILABILITY, "Jiandaoyun is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return key.length() > 0
                && key.length() <= 1024
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class ProviderApp {
        public String app_id;
        public String name;
    }

    private static final class AppPage {
        public ProviderApp[] apps;
    }

    private static final class ProviderError {
        public long code;
    }

    private static boolean rateLimited(byte[] body) {
        try {
            ProviderError error = JSON.readValue(body, ProviderError.class);
            return error != null && error.code == 8303;
        } catch (IOException malformed) {
            return false;
        }
    }

    private static QueryAttempt<ListAppsPageOutput> decodePage(byte[] body, long skip, long limit)
            throws IOException {
        AppPage page = JSON.readValue(body, AppPage.class);
        if (page == null || page.apps == null) return invalid();
        java.util.List<ListAppsPageOutput.AppMetadata> apps =
                new java.util.ArrayList<>(page.apps.length);
        for (ProviderApp app : page.apps) {
            if (app == null
                    || app.app_id == null
                    || app.app_id.isEmpty()
                    || app.name == null
                    || app.name.isEmpty()) return invalid();
            apps.add(new ListAppsPageOutput.AppMetadata(app.app_id, app.name));
        }
        return QueryAttempt.branch(
                "listed",
                new ListAppsPageOutput(apps, apps.size() == limit ? skip + limit : 0),
                Receipt.empty());
    }

    private static QueryAttempt<ListAppsPageOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid app response");
    }

    private static QueryAttempt<ListAppsPageOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListAppsPageOutput(java.util.Collections.emptyList(), 0),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ListAppsPageOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
