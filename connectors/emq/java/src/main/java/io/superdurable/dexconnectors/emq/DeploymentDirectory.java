// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.emq;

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

/** The EMQX Cloud deployments query and its operation-specific Dex Step configuration. */
public final class DeploymentDirectory {
    private static final String CONNECTOR = "emq";
    private static final String OPERATION = "listDeployments";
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

    private DeploymentDirectory() {}

    /** Empty input for the listDeployments query. */
    public static final class ListDeploymentsInput {
        @com.fasterxml.jackson.annotation.JsonValue
        private java.util.Map<String, Object> emptyObject() {
            return java.util.Collections.emptyMap();
        }
    }

    /** Platform API key pair resolved for each deployment query. */
    public static final class Credentials {
        /** Secret API key used as the Basic username. */
        public final SecretString platformApiKey;

        /** Secret paired with the Platform API key. */
        public final SecretString platformApiSecret;

        /** Bind a Platform API key and its secret. */
        public Credentials(SecretString platformApiKey, SecretString platformApiSecret) {
            this.platformApiKey = platformApiKey;
            this.platformApiSecret = platformApiSecret;
        }
    }

    /** Concrete Dex Step input for the deployment page. */
    public static final class ListDeploymentsResult extends QueryResult<ListDeploymentsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListDeploymentsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListDeploymentsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the deployment query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListDeploymentsInput, ListDeploymentsOutput, ListDeploymentsResult>
                    newListDeploymentsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListDeploymentsInput, ListDeploymentsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListDeploymentsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("EMQX Cloud connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListDeploymentsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListDeploymentsOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "emq".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("EMQX Cloud connection is missing"));
        if (!"emq".equals(selected.getProvider()))
            throw new IllegalArgumentException("EMQX Cloud connection provider differs");
        String platformEndpoint = "";
        long timeout = 10000000000L;
        int limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "platformEndpoint":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid EMQX Cloud base URL");
                    if (!value.textValue().isEmpty()) platformEndpoint = value.textValue();
                    break;
                case "timeout":
                    if (value.isIntegralNumber()
                            && value.canConvertToLong()
                            && value.longValue() == 0) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() <= 0)
                        throw new IllegalArgumentException("Invalid EMQX Cloud timeout setting");
                    timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isIntegralNumber()
                            && value.canConvertToInt()
                            && value.intValue() == 0) break;
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid EMQX Cloud response limit");
                    limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown EMQX Cloud configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("emq", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("platform_api_key").isTextual()
                                    || !material.path("platform_api_secret").isTextual())
                                throw new IllegalArgumentException(
                                        "Invalid EMQX Cloud credential fields");
                            return new Credentials(
                                    new SecretString(material.get("platform_api_key").textValue()),
                                    new SecretString(
                                            material.get("platform_api_secret").textValue()));
                        },
                        null);
        return new ListDeploymentsOperation(
                platformEndpoint,
                provider,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        platformEndpoint.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one deployment page using bounded responses and a redirect-safe transport. */
    public static final class ListDeploymentsOperation
            implements Query<ListDeploymentsInput, ListDeploymentsOutput> {
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
        private final int maxResponseBytes;
        private final String platformEndpoint;

        /**
         * Bind the scoped Platform endpoint and call-time credentials with the manifest defaults.
         */
        public ListDeploymentsOperation(
                String platformEndpoint, CredentialProvider<Credentials> credentials) {
            this(
                    platformEndpoint,
                    credentials,
                    new ProviderHttpClient(
                            Duration.ofSeconds(10),
                            platformEndpoint.startsWith("http://")
                                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                    : AddressPolicy.PUBLIC_HTTPS),
                    1048576);
        }

        /**
         * Bind a scoped endpoint, transport, and a response limit from one byte through sixteen
         * MiB.
         */
        public ListDeploymentsOperation(
                String platformEndpoint,
                CredentialProvider<Credentials> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this.platformEndpoint = ProviderHttp.validateBaseUrl(platformEndpoint);
            java.net.URI uri = java.net.URI.create(platformEndpoint);
            if (!"/public_api/v1".equals(uri.getRawPath())
                    || ("http".equals(uri.getScheme())
                            && !java.util.Arrays.asList("localhost", "127.0.0.1", "[::1]")
                                    .contains(uri.getHost())))
                throw new IllegalArgumentException(
                        "EMQX Cloud Platform endpoint must end in /public_api/v1");
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0 || maxResponseBytes > (16 << 20)) {
                throw new IllegalArgumentException("EMQX Cloud response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ListDeploymentsOutput> invoke(Call call, ListDeploymentsInput input)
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
                        "EMQX Cloud credentials are unavailable or invalid");
            String pair =
                    account.platformApiKey.reveal() + ":" + account.platformApiSecret.reveal();
            String auth =
                    "Basic "
                            + java.util.Base64.getEncoder()
                                    .encodeToString(
                                            pair.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("GET", platformEndpoint + "/deployments")
                            .header("Accept", "application/json")
                            .header("Authorization", auth)
                            .build();
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(response);
                if (status != 200) {
                    FailureKind kind =
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION;
                    return failed("providerRejected", kind, "EMQX Cloud rejected HTTP " + status);
                }
                byte[] body = response.readBoundedBody(maxResponseBytes);
                try {
                    return decodePage(body);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "EMQX Cloud response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "EMQX Cloud request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/emq/operation-definitions.json";
        try (InputStream input = DeploymentDirectory.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ListDeploymentsOutput> classifyStatus(
            ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT,
                    "EMQX Cloud rate limited the deployments request",
                    delay);
        return retry(FailureKind.AVAILABILITY, "EMQX Cloud is temporarily unavailable", delay);
    }

    private static boolean validCredentials(Credentials account) {
        return validBasicCredential(account.platformApiKey)
                && account.platformApiKey.reveal().indexOf(':') < 0
                && validBasicCredential(account.platformApiSecret);
    }

    private static boolean validBasicCredential(SecretString value) {
        return value != null
                && !value.reveal().isEmpty()
                && value.reveal().length() <= 512
                && value.reveal().chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class DeploymentRow {
        @JsonProperty("deploymentID")
        public String deploymentId;

        @JsonProperty("deploymentName")
        public String deploymentName;

        @JsonProperty("deploymentType")
        public String deploymentType;

        @JsonProperty("projectName")
        public String projectName;

        @JsonProperty("region")
        public String region;

        @JsonProperty("status")
        public String status;

        @JsonProperty("version")
        public String version;

        @JsonProperty("platform")
        public String platform;

        @JsonProperty("connections")
        public Long connections;

        @JsonProperty("tps")
        public Long tps;

        @JsonProperty("createAt")
        public String createdAt;
    }

    private static QueryAttempt<ListDeploymentsOutput> decodePage(byte[] body) throws IOException {
        DeploymentRow[] rows =
                JSON.readValue(
                        new String(body, java.nio.charset.StandardCharsets.UTF_8),
                        DeploymentRow[].class);
        if (rows == null) return invalid();
        java.util.List<ListDeploymentsOutput.Deployment> deployments = new java.util.ArrayList<>();
        for (DeploymentRow row : rows) {
            if (row == null
                    || row.deploymentId == null
                    || row.deploymentId.isEmpty()
                    || row.deploymentName == null
                    || row.deploymentName.isEmpty()
                    || row.deploymentType == null
                    || row.deploymentType.isEmpty()
                    || row.status == null
                    || row.status.isEmpty()
                    || row.connections == null
                    || row.connections < 0
                    || row.tps == null
                    || row.tps < 0) return invalid();
            deployments.add(
                    new ListDeploymentsOutput.Deployment(
                            row.deploymentId,
                            row.deploymentName,
                            row.deploymentType,
                            row.projectName == null ? "" : row.projectName,
                            row.region == null ? "" : row.region,
                            row.status,
                            row.version == null ? "" : row.version,
                            row.platform == null ? "" : row.platform,
                            row.connections,
                            row.tps,
                            row.createdAt == null ? "" : row.createdAt));
        }
        return QueryAttempt.branch(
                "listed", new ListDeploymentsOutput(deployments), Receipt.empty());
    }

    private static QueryAttempt<ListDeploymentsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid deployments response");
    }

    private static QueryAttempt<ListDeploymentsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListDeploymentsOutput(java.util.Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ListDeploymentsOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
