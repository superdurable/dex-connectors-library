// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pgyer;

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

/** The Pgyer uploaded app query and its operation-specific Dex Step configuration. */
public final class UploadedAppDirectory {
    private static final String CONNECTOR = "pgyer";
    private static final String OPERATION = "listUploadedApps";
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

    private UploadedAppDirectory() {}

    /** Select one uploaded app page. */
    public static final class ListUploadedAppsInput {
        /** page is a positive page number; zero asks Pgyer for its first page. */
        public final long page;

        /** Restore ListUploadedAppsInput from Dex wire fields. */
        @JsonCreator
        public ListUploadedAppsInput(@JsonProperty("page") long page) {
            this.page = page;
        }
    }

    /** Concrete Dex Step input for a uploaded app result. */
    public static final class ListUploadedAppsResult extends QueryResult<UploadedAppPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListUploadedAppsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") UploadedAppPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the uploaded app query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListUploadedAppsInput, UploadedAppPage, ListUploadedAppsResult>
                    newListUploadedAppsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListUploadedAppsInput, UploadedAppPage> operation,
                            ConnectionRef connection,
                            Function<I, ListUploadedAppsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Pgyer connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListUploadedAppsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListUploadedAppsOperation fromProject(
            LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "pgyer".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Pgyer connection is missing"));
        if (!"pgyer".equals(selected.getProvider()))
            throw new IllegalArgumentException("Pgyer connection provider differs");
        String base = "https://www.pgyer.com";
        long timeout = 15000000000L;
        int limit = 1 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Pgyer API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Pgyer timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Pgyer response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Pgyer configuration field");
            }
        }
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(base).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("pgyer", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid Pgyer credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new ListUploadedAppsOperation(
                provider, base, new ProviderHttpClient(Duration.ofNanos(timeout), policy), limit);
    }

    /** Reads one uploaded app list using bounded responses and a redirect-safe transport. */
    public static final class ListUploadedAppsOperation
            implements Query<ListUploadedAppsInput, UploadedAppPage> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;

        /** Use the deployment origin and the timeout and byte limit from the manifest. */
        public ListUploadedAppsOperation(
                CredentialProvider<SecretString> credentials, String baseUrl) {
            this(
                    credentials,
                    baseUrl,
                    new ProviderHttpClient(
                            Duration.ofSeconds(15),
                            java.net.URI.create(baseUrl).getScheme().equalsIgnoreCase("http")
                                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                    : AddressPolicy.PUBLIC_HTTPS),
                    1048576);
        }

        /** Use a configured provider base URL, transport and positive response size limit. */
        public ListUploadedAppsOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            String origin = ProviderHttp.validateBaseUrl(baseUrl);
            this.endpoint = origin;
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("Pgyer response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<UploadedAppPage> invoke(Call call, ListUploadedAppsInput input)
                throws InterruptedException {
            if (input.page < 0 || input.page > 10000)
                return failed("defect", FailureKind.VALIDATION, "Invalid Pgyer page");
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid Pgyer API token");
            java.util.Map<String, java.util.List<String>> form = new java.util.TreeMap<>();
            form.put("_api_key", java.util.Collections.singletonList(key.reveal()));
            if (input.page != 0)
                form.put("page", java.util.Collections.singletonList(Long.toString(input.page)));
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("POST", endpoint + "/apiv2/app/listMy")
                            .header("Accept", "application/json")
                            .header("Content-Type", "application/x-www-form-urlencoded")
                            .body(
                                    ProviderHttp.encodeQueryValues(form)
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
                                            : (status == 400 || status == 404
                                                    ? FailureKind.VALIDATION
                                                    : FailureKind.PROVIDER_REJECTION),
                            "Pgyer rejected the request");
                try {
                    return decodePage(body, response);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Pgyer response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "Pgyer request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/pgyer/operation-definitions.json";
        try (InputStream input = UploadedAppDirectory.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<UploadedAppPage> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, "Pgyer rate limited the request", delay);
        return retry(FailureKind.AVAILABILITY, "Pgyer is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return key.length() > 0
                && key.length() <= 512
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class ProviderPage {
        public Long code;
        public ProviderBuild[] data;
    }

    private static final class ProviderBuild {
        public String appKey;
        public String buildKey;
        public String buildName;
        public long buildType;
        public String buildVersion;
        public String buildCreated;
    }

    private static QueryAttempt<UploadedAppPage> decodePage(
            byte[] body, ProviderHttpResponse response) throws IOException {
        ProviderPage page = JSON.readValue(body, ProviderPage.class);
        if (page == null || page.code == null) return invalid();
        long code = page.code;
        if (code != 0) {
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (code == 1098)
                return retry(FailureKind.RATE_LIMIT, "Pgyer hourly API limit reached", delay);
            if (code == 1003 || code == 1188)
                return retry(FailureKind.AVAILABILITY, "Pgyer temporarily unavailable", delay);
            FailureKind kind = FailureKind.PROVIDER_REJECTION;
            if (code == 1001 || code == 1002 || code == 1055) kind = FailureKind.AUTHENTICATION;
            if (code == 1122 || code == 1124) kind = FailureKind.AUTHORIZATION;
            return failed("providerRejected", kind, "Pgyer rejected the request");
        }
        if (page.data == null || page.data.length > 100) return invalid();
        java.util.List<UploadedAppPage.UploadedApp> apps =
                new java.util.ArrayList<>(page.data.length);
        for (ProviderBuild build : page.data) {
            if (build == null
                    || build.appKey == null
                    || build.appKey.isEmpty()
                    || build.buildKey == null
                    || build.buildKey.isEmpty()
                    || build.buildName == null
                    || build.buildName.isEmpty()
                    || (build.buildType != 1 && build.buildType != 2)) return invalid();
            apps.add(
                    new UploadedAppPage.UploadedApp(
                            build.appKey,
                            build.buildKey,
                            build.buildName,
                            build.buildType,
                            build.buildVersion,
                            build.buildCreated));
        }
        return QueryAttempt.branch("listed", new UploadedAppPage(apps), Receipt.empty());
    }

    private static QueryAttempt<UploadedAppPage> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid uploaded app response");
    }

    private static QueryAttempt<UploadedAppPage> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new UploadedAppPage(java.util.Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<UploadedAppPage> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
