// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jihugitlab;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.time.Duration;
import java.time.Instant;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.function.Function;

/** The JiHu GitLab project query and its operation-specific Dex Step configuration. */
public final class MemberProjectDirectory {
    private static final String CONNECTOR = "jihugitlab";
    private static final String OPERATION = "listMemberProjects";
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

    private MemberProjectDirectory() {}

    /** Select one project page. */
    public static final class ListMemberProjectsInput {
        /** page is the one-based project page number. */
        public final long page;

        /** perPage is the number of projects requested, from 1 to 100. */
        public final long perPage;

        /** Restore ListMemberProjectsInput from Dex wire fields. */
        @JsonCreator
        public ListMemberProjectsInput(
                @JsonProperty("page") long page, @JsonProperty("perPage") long perPage) {
            this.page = page;
            this.perPage = perPage;
        }
    }

    /** Concrete Dex Step input for a project result. */
    public static final class ListMemberProjectsResult
            extends QueryResult<ListMemberProjectsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListMemberProjectsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListMemberProjectsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the project query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListMemberProjectsInput,
                            ListMemberProjectsOutput,
                            ListMemberProjectsResult>
                    newListMemberProjectsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListMemberProjectsInput, ListMemberProjectsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListMemberProjectsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("JiHu GitLab connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListMemberProjectsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListMemberProjectsOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "jihugitlab".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("JiHu GitLab connection is missing"));
        if (!"jihugitlab".equals(selected.getProvider()))
            throw new IllegalArgumentException("JiHu GitLab connection provider differs");
        String base = "https://jihulab.com";
        long timeout = 10000000000L;
        int limit = 2 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (value.isNull()) break;
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid JiHu GitLab API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "timeout":
                    if (value.isNull() || (value.isTextual() && value.textValue().isEmpty())) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid JiHu GitLab timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isNull() || (value.isTextual() && value.textValue().isEmpty())) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid JiHu GitLab response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown JiHu GitLab configuration field");
            }
        }
        AddressPolicy policy =
                base.regionMatches(true, 0, "http://", 0, 7)
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("jihugitlab", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException(
                                        "Invalid JiHu GitLab credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new ListMemberProjectsOperation(
                provider, base, new ProviderHttpClient(Duration.ofNanos(timeout), policy), limit);
    }

    /** Reads one member project list using bounded responses and a redirect-safe transport. */
    public static final class ListMemberProjectsOperation
            implements Query<ListMemberProjectsInput, ListMemberProjectsOutput> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;

        /** Use the deployment origin and the timeout and byte limit from the manifest. */
        public ListMemberProjectsOperation(
                CredentialProvider<SecretString> credentials, String baseUrl) {
            this(
                    credentials,
                    baseUrl,
                    new ProviderHttpClient(
                            Duration.ofSeconds(10),
                            baseUrl != null && baseUrl.regionMatches(true, 0, "http://", 0, 7)
                                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                    : AddressPolicy.PUBLIC_HTTPS),
                    2097152);
        }

        /** Use a configured provider base URL, transport and positive response size limit. */
        public ListMemberProjectsOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            String origin =
                    ProviderHttp.validateBaseUrl(
                            "".equals(baseUrl) ? "https://jihulab.com" : baseUrl);
            if (!URI.create(origin).getPath().isEmpty())
                throw new IllegalArgumentException(
                        "JiHu GitLab requires a deployment origin without a path");
            this.endpoint = origin;
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("JiHu GitLab response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ListMemberProjectsOutput> invoke(
                Call call, ListMemberProjectsInput input) throws InterruptedException {
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | RuntimeException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed(
                        "defect", FailureKind.AUTHENTICATION, "Invalid JiHu GitLab API token");
            if (input == null)
                return failed("defect", FailureKind.VALIDATION, "Missing pagination");
            long page = input.page == 0 ? 1 : input.page,
                    size = input.perPage == 0 ? 20 : input.perPage;
            if (page < 1 || page > 50000 || size < 1 || size > 100)
                return failed("defect", FailureKind.VALIDATION, "Invalid JiHu GitLab pagination");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder(
                                    "GET",
                                    endpoint
                                            + "/api/v4/projects?membership=true&page="
                                            + page
                                            + "&per_page="
                                            + size)
                            .header("Private-Token", key.reveal())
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
                            "JiHu GitLab rejected the request");
                try {
                    return decodePage(
                            body,
                            page,
                            size,
                            response.getHeaders().first("X-Next-Page"),
                            key.reveal());
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "JiHu GitLab response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "JiHu GitLab request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/jihugitlab/operation-definitions.json";
        try (InputStream input = MemberProjectDirectory.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ListMemberProjectsOutput> classifyStatus(
            ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, "JiHu GitLab rate limited the request", delay);
        return retry(FailureKind.AVAILABILITY, "JiHu GitLab is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return key.length() <= 512 && ProviderHttp.isHeaderSafeCredential(key);
    }

    private static final class ProviderProject {
        public long id;
        public String name;

        @JsonProperty("path_with_namespace")
        public String path;
    }

    private static boolean hasGoSpaceAtEdge(String value) {
        return isGoSpace(value.codePointAt(0)) || isGoSpace(value.codePointBefore(value.length()));
    }

    private static boolean isGoSpace(int codePoint) {
        return codePoint >= 9 && codePoint <= 13
                || codePoint == 0x85
                || Character.isSpaceChar(codePoint);
    }

    private static QueryAttempt<ListMemberProjectsOutput> decodePage(
            byte[] body, long page, long perPage, String nextHeader, String key)
            throws IOException {
        ProviderProject[] records =
                JSON.readValue(
                        new String(body, java.nio.charset.StandardCharsets.UTF_8),
                        ProviderProject[].class);
        if (records == null || records.length > perPage) return invalid();
        java.util.List<ListMemberProjectsOutput.MemberProject> projects =
                new java.util.ArrayList<>(records.length);
        for (ProviderProject project : records) {
            if (project == null
                    || project.id <= 0
                    || project.name == null
                    || project.name.isEmpty()
                    || project.name.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 512
                    || project.path == null
                    || project.path.isEmpty()
                    || project.path.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 1024
                    || hasGoSpaceAtEdge(project.path)) return invalid();
            projects.add(
                    new ListMemberProjectsOutput.MemberProject(
                            project.id, project.name, project.path));
        }
        long nextPage = 0;
        if (nextHeader != null && !nextHeader.isEmpty()) {
            if (!nextHeader.matches("[+]?[0-9]+")) return invalid();
            try {
                nextPage = Long.parseLong(nextHeader);
            } catch (NumberFormatException tooLarge) {
                return invalid();
            }
            if (nextPage <= page || nextPage > 50000) return invalid();
        }
        for (ListMemberProjectsOutput.MemberProject project : projects) {
            if (project.name.contains(key) || project.path.contains(key))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "JiHu GitLab returned the connection credential");
        }
        return QueryAttempt.branch(
                "listed", new ListMemberProjectsOutput(projects, nextPage), Receipt.empty());
    }

    private static QueryAttempt<ListMemberProjectsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid project response");
    }

    private static QueryAttempt<ListMemberProjectsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListMemberProjectsOutput(java.util.Collections.emptyList(), 0),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ListMemberProjectsOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
