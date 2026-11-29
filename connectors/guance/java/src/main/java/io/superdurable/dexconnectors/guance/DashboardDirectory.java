// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.guance;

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

/** The Guance dashboard query and its operation-specific Dex Step configuration. */
public final class DashboardDirectory {
    private static final String CONNECTOR = "guance";
    private static final String OPERATION = "listDashboardsPage";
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

    private DashboardDirectory() {}

    /** Select one page of dashboards. */
    public static final class ListDashboardsPageInput {
        /** One-based page index. Zero selects the first page. */
        public final long pageIndex;

        /** Dashboard count per page, from one to 100. Zero selects ten. */
        public final long pageSize;

        /** Restore the ListDashboardsPageInput fields from the Dex payload. */
        @JsonCreator
        public ListDashboardsPageInput(
                @JsonProperty("pageIndex") long pageIndex,
                @JsonProperty("pageSize") long pageSize) {
            this.pageIndex = pageIndex;
            this.pageSize = pageSize;
        }
    }

    /** Concrete Dex Step input for a dashboard result. */
    public static final class ListDashboardsPageResult
            extends QueryResult<ListDashboardsPageOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListDashboardsPageResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListDashboardsPageOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the dashboard query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListDashboardsPageInput,
                            ListDashboardsPageOutput,
                            ListDashboardsPageResult>
                    newListDashboardsPageStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListDashboardsPageInput, ListDashboardsPageOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListDashboardsPageInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Guance connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListDashboardsPageResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListDashboardsPageOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "guance".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Guance connection is missing"));
        if (!"guance".equals(selected.getProvider()))
            throw new IllegalArgumentException("Guance connection provider differs");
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
                        throw new IllegalArgumentException("Invalid Guance timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Guance response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Guance configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("guance", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid Guance credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new ListDashboardsPageOperation(
                provider,
                new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one dashboard list using bounded responses and a redirect-safe transport. */
    public static final class ListDashboardsPageOperation
            implements Query<ListDashboardsPageInput, ListDashboardsPageOutput> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private static final String ENDPOINT = "https://openapi.guance.com/api/v1/dashboards/list";
        private final int maxResponseBytes;

        /** Use the fixed provider endpoint with the manifest timeout and response limit. */
        public ListDashboardsPageOperation(CredentialProvider<SecretString> credentials) {
            this(
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                    1 << 20);
        }

        /**
         * Bind the credential provider, caller-owned transport and maximum response size in bytes.
         */
        public ListDashboardsPageOperation(
                CredentialProvider<SecretString> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0 || maxResponseBytes > (16 << 20)) {
                throw new IllegalArgumentException("Guance response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ListDashboardsPageOutput> invoke(
                Call call, ListDashboardsPageInput input) throws InterruptedException {
            long pageIndex = input.pageIndex == 0 ? 1 : input.pageIndex;
            long pageSize = input.pageSize == 0 ? 10 : input.pageSize;
            if (pageIndex < 1 || pageSize < 1 || pageSize > 100)
                return failed("defect", FailureKind.VALIDATION, "Invalid Guance pagination");
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid Guance API token");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder(
                                    "GET",
                                    ENDPOINT + "?pageIndex=" + pageIndex + "&pageSize=" + pageSize)
                            .header("Accept", "application/json")
                            .header("Df-Api-Key", key.reveal())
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
                            "Guance rejected the request");
                byte[] body = response.readBoundedBody(maxResponseBytes);
                try {
                    return decodePage(body, pageIndex);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Guance response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "Guance request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/guance/operation-definitions.json";
        try (InputStream input = DashboardDirectory.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ListDashboardsPageOutput> classifyStatus(
            ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, "Guance rate limited the page request", delay);
        return retry(FailureKind.AVAILABILITY, "Guance is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return key.length() > 0
                && key.length() <= 1024
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class ProviderDashboard {
        public String uuid;
        public String name;
    }

    private static final class PageInfo {
        public long count;
        public long pageIndex;
        public long pageSize;
        public long totalCount;
    }

    private static final class DashboardPage {
        public Long code;
        public Boolean success;
        public PageInfo pageInfo;
        public ProviderDashboard[] content;
    }

    private static QueryAttempt<ListDashboardsPageOutput> decodePage(byte[] body, long pageIndex)
            throws IOException {
        DashboardPage page = JSON.readValue(body, DashboardPage.class);
        if (page == null || page.code == null || page.success == null) return invalid();
        if (!page.success || page.code != 200)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Guance rejected the dashboard list");
        PageInfo info = page.pageInfo;
        if (info == null
                || page.content == null
                || info.count != page.content.length
                || info.pageIndex != pageIndex
                || info.pageSize < 1
                || info.pageSize > 100
                || info.totalCount < info.count) return invalid();
        java.util.List<ListDashboardsPageOutput.DashboardMetadata> dashboards =
                new java.util.ArrayList<>(page.content.length);
        for (ProviderDashboard dashboard : page.content) {
            if (dashboard == null
                    || dashboard.uuid == null
                    || dashboard.uuid.isEmpty()
                    || dashboard.name == null
                    || dashboard.name.isEmpty()) return invalid();
            dashboards.add(
                    new ListDashboardsPageOutput.DashboardMetadata(dashboard.uuid, dashboard.name));
        }
        return QueryAttempt.branch(
                "listed",
                new ListDashboardsPageOutput(
                        dashboards, info.totalCount, info.pageIndex, info.pageSize),
                Receipt.empty());
    }

    private static QueryAttempt<ListDashboardsPageOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid dashboard response");
    }

    private static QueryAttempt<ListDashboardsPageOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListDashboardsPageOutput(java.util.Collections.emptyList(), 0, 0, 0),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ListDashboardsPageOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
