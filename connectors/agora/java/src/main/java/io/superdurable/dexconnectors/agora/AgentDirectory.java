// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.agora;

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

/** The Agora running agents query and its operation-specific Dex Step configuration. */
public final class AgentDirectory {
    private static final String CONNECTOR = "agora";
    private static final String OPERATION = "listRunningAgents";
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

    private AgentDirectory() {}

    /** Empty input for the listRunningAgents query. */
    public static final class ListRunningAgentsInput {
        @com.fasterxml.jackson.annotation.JsonValue
        private java.util.Map<String, Object> emptyObject() {
            return java.util.Collections.emptyMap();
        }
    }

    /** Credentials for Agora's project-specific Basic-authenticated endpoint. */
    public static final class Credentials {
        /** Project App ID, exactly 32 hexadecimal characters. */
        public final String appId;

        /** RESTful API key username from the Agora console. */
        public final String customerId;

        /** Password paired with the RESTful API key. */
        public final SecretString customerSecret;

        /** Bind the project and its REST API key pair. */
        public Credentials(String appId, String customerId, SecretString customerSecret) {
            this.appId = appId;
            this.customerId = customerId;
            this.customerSecret = customerSecret;
        }
    }

    /** Concrete Dex Step input for the running agent page. */
    public static final class ListRunningAgentsResult extends QueryResult<RunningAgents> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListRunningAgentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") RunningAgents value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the running agent query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListRunningAgentsInput, RunningAgents, ListRunningAgentsResult>
                    newListRunningAgentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListRunningAgentsInput, RunningAgents> operation,
                            ConnectionRef connection,
                            Function<I, ListRunningAgentsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Agora connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListRunningAgentsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListRunningAgentsOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "agora".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Agora connection is missing"));
        if (!"agora".equals(selected.getProvider()))
            throw new IllegalArgumentException("Agora connection provider differs");
        String baseUrl = "https://api.agora.io";
        long timeout = 15000000000L;
        int limit = 65536;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Agora base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isIntegralNumber()
                            && value.canConvertToLong()
                            && value.longValue() == 0) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() <= 0)
                        throw new IllegalArgumentException("Invalid Agora timeout setting");
                    timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isIntegralNumber()
                            && value.canConvertToInt()
                            && value.intValue() == 0) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Agora response limit");
                    limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Agora configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("agora", connectionName),
                        material -> {
                            if (material.size() != 3
                                    || !material.path("appId").isTextual()
                                    || !material.path("customerId").isTextual()
                                    || !material.path("customerSecret").isTextual())
                                throw new IllegalArgumentException(
                                        "Invalid Agora credential fields");
                            return new Credentials(
                                    material.get("appId").textValue(),
                                    material.get("customerId").textValue(),
                                    new SecretString(material.get("customerSecret").textValue()));
                        },
                        null);
        return new ListRunningAgentsOperation(
                baseUrl,
                provider,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one running agent page using bounded responses and a redirect-safe transport. */
    public static final class ListRunningAgentsOperation
            implements Query<ListRunningAgentsInput, RunningAgents> {
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
        private final int maxResponseBytes;
        private final String baseUrl;

        /**
         * Bind a call-time key provider with the default fifteen-second timeout and 64 KiB response
         * limit.
         */
        public ListRunningAgentsOperation(CredentialProvider<Credentials> credentials) {
            this(
                    "https://api.agora.io",
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                    65536);
        }

        /** Bind an API origin, caller-owned transport, and positive response limit in bytes. */
        public ListRunningAgentsOperation(
                String baseUrl,
                CredentialProvider<Credentials> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
            if (!java.net.URI.create(this.baseUrl).getRawPath().isEmpty())
                throw new IllegalArgumentException("Agora API URL must be a host root");
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("Agora response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<RunningAgents> invoke(Call call, ListRunningAgentsInput input)
                throws InterruptedException {
            Credentials account;
            try {
                account = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                account = null;
            }
            if (account == null || !validCredentials(account))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Agora credentials are unavailable or invalid");
            String pair = account.customerId + ":" + account.customerSecret.reveal();
            String auth =
                    "Basic "
                            + java.util.Base64.getEncoder()
                                    .encodeToString(
                                            pair.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder(
                                    "GET",
                                    baseUrl
                                            + "/api/conversational-ai-agent/v2/projects/"
                                            + account.appId
                                            + "/agents")
                            .header("Accept", "application/json")
                            .header("Authorization", auth)
                            .build();
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(response);
                byte[] body = response.readBoundedBody(maxResponseBytes);
                if (status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Agora rejected the agent list request");
                try {
                    return decodePage(body);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Agora response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.TRANSPORT, "Agora request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/agora/operation-definitions.json";
        try (InputStream input = AgentDirectory.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<RunningAgents> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT, "Agora rate limited the running agents request", delay);
        return retry(FailureKind.AVAILABILITY, "Agora is temporarily unavailable", delay);
    }

    private static boolean validCredentials(Credentials account) {
        return account.appId != null
                && account.appId.matches("[0-9A-Fa-f]{32}")
                && account.customerId != null
                && !account.customerId.isEmpty()
                && account.customerId.length() <= 128
                && account.customerId.chars().allMatch(c -> c >= 33 && c <= 126 && c != ':')
                && account.customerSecret != null
                && !account.customerSecret.reveal().isEmpty();
    }

    private static final class PageEnvelope {
        public String status;
        public PageData data;
        public PageMeta meta;
    }

    private static final class PageData {
        public long count;
        public java.util.List<AgentRow> list;
    }

    private static final class PageMeta {
        public long total;
        public String cursor;
    }

    private static final class AgentRow {
        @JsonProperty("agent_id")
        public String id;

        public String status;

        @JsonProperty("start_ts")
        public long start;
    }

    private static QueryAttempt<RunningAgents> decodePage(byte[] body) throws IOException {
        String document =
                java.nio.charset.StandardCharsets.UTF_8
                        .newDecoder()
                        .decode(java.nio.ByteBuffer.wrap(body))
                        .toString();
        PageEnvelope page = JSON.readValue(document, PageEnvelope.class);
        if (page == null
                || !"ok".equals(page.status)
                || page.data == null
                || page.meta == null
                || page.data.list == null
                || page.data.count != page.data.list.size()
                || page.data.count > 20
                || page.meta.total < page.data.count) return invalid();
        java.util.List<RunningAgents.RunningAgent> agents = new java.util.ArrayList<>();
        for (AgentRow row : page.data.list) {
            if (row == null
                    || row.id == null
                    || row.id.isEmpty()
                    || !"RUNNING".equals(row.status)
                    || row.start <= 0) return invalid();
            agents.add(new RunningAgents.RunningAgent(row.id, row.status, row.start));
        }
        return QueryAttempt.branch(
                "listed",
                new RunningAgents(
                        page.data.count,
                        agents,
                        page.meta.total,
                        page.meta.cursor == null ? "" : page.meta.cursor),
                Receipt.empty());
    }

    private static QueryAttempt<RunningAgents> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid running agents response");
    }

    private static QueryAttempt<RunningAgents> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new RunningAgents(0, java.util.Collections.emptyList(), 0, ""),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<RunningAgents> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
