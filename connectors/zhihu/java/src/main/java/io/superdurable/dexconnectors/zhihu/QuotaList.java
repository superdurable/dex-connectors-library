// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihu;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.io.InputStream;
import java.time.Clock;
import java.time.Duration;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.function.Function;

/** The Zhihu account quota query and its operation-specific Dex Step configuration. */
public final class QuotaList {
    private static final String CONNECTOR = "zhihu";
    private static final String OPERATION = "listQuotas";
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

    private QuotaList() {}

    /** Empty input for the listQuotas query. */
    public static final class ListQuotasInput {
        @com.fasterxml.jackson.annotation.JsonValue
        private java.util.Map<String, Object> emptyObject() {
            return java.util.Collections.emptyMap();
        }
    }

    /** Concrete Dex Step input for the account quota result. */
    public static final class ListQuotasResult extends QueryResult<QuotaPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListQuotasResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") QuotaPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the account quota query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListQuotasInput, QuotaPage, ListQuotasResult>
                    newListQuotasStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListQuotasInput, QuotaPage> operation,
                            ConnectionRef connection,
                            Function<I, ListQuotasInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Zhihu connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListQuotasResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListQuotasOperation fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "zhihu".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Zhihu connection is missing"));
        if (!"zhihu".equals(selected.getProvider()))
            throw new IllegalArgumentException("Zhihu connection provider differs");
        long timeout = 15000000000L;
        String baseUrl = "https://developer.zhihu.com";
        int limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Zhihu base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Zhihu timeout setting");
                    if (value.longValue() > 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Zhihu response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Zhihu configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("zhihu", connectionName),
                        material -> {
                            JsonNode token = material.get("access_secret");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid Zhihu credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new ListQuotasOperation(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Reads one account quota using bounded responses and a redirect-safe transport. */
    public static final class ListQuotasOperation implements Query<ListQuotasInput, QuotaPage> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;
        private final Clock clock;

        /**
         * Bind a call-time key provider with the default 15-second timeout and 1 MiB response
         * limit.
         */
        public ListQuotasOperation(CredentialProvider<SecretString> credentials) {
            this(
                    credentials,
                    new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                    1048576);
        }

        /** Bind a caller-owned transport and a positive response limit in bytes. */
        public ListQuotasOperation(
                CredentialProvider<SecretString> credentials,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this(credentials, "https://developer.zhihu.com", transport, maxResponseBytes);
        }

        /**
         * Use a trusted provider base URL with a caller-owned transport and a positive byte limit.
         */
        public ListQuotasOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this(credentials, baseUrl, transport, maxResponseBytes, Clock.systemUTC());
        }

        ListQuotasOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes,
                Clock clock) {
            this.clock = Objects.requireNonNull(clock);
            this.endpoint =
                    ProviderHttp.validateBaseUrl(
                            baseUrl == null || baseUrl.isEmpty()
                                    ? "https://developer.zhihu.com"
                                    : baseUrl);
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("Zhihu response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<QuotaPage> invoke(Call call, ListQuotasInput input)
                throws InterruptedException {
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid Zhihu Access Secret");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("GET", endpoint + "/api/v1/quota")
                            .header("Authorization", "Bearer " + key.reveal())
                            .header(
                                    "X-Request-Timestamp",
                                    Long.toString(clock.instant().getEpochSecond()))
                            .header("Accept", "application/json")
                            .build();
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), clock.instant());
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(status, delay);
                byte[] body = response.readBoundedBody(maxResponseBytes);
                if (status != 200)
                    return failed(
                            "providerRejected",
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : status == 400 || status == 404
                                                    ? FailureKind.VALIDATION
                                                    : FailureKind.PROVIDER_REJECTION,
                            "Zhihu rejected the request");
                try {
                    return decodeQuota(body, delay);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Zhihu response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "Zhihu request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/zhihu/operation-definitions.json";
        try (InputStream input = QuotaList.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<QuotaPage> classifyStatus(int status, Duration delay) {
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT, "Zhihu rate limited the account quota request", delay);
        return retry(FailureKind.AVAILABILITY, "Zhihu is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return !key.isEmpty()
                && key.length() <= 2048
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class QuotaEnvelope {
        public Long code;
        public java.util.List<WireQuota> data;
    }

    private static final class WireQuota {
        public String apiId, apiName;
        public Long totalQuota, totalUsed, remainingQuota;
    }

    private static QueryAttempt<QuotaPage> decodeQuota(byte[] body, Duration delay)
            throws IOException {
        QuotaEnvelope envelope =
                JSON.readValue(
                        new String(body, java.nio.charset.StandardCharsets.UTF_8),
                        QuotaEnvelope.class);
        if (envelope == null || envelope.code == null) return invalid();
        long code = envelope.code;
        if (code == 30001)
            return retry(FailureKind.RATE_LIMIT, "Zhihu rate limited the quota request", delay);
        if (code == 90001)
            return retry(
                    FailureKind.AVAILABILITY, "Zhihu quota data is temporarily unavailable", delay);
        if (code != 0)
            return failed(
                    "providerRejected",
                    code == 20001
                            ? FailureKind.AUTHENTICATION
                            : code == 10001
                                    ? FailureKind.VALIDATION
                                    : FailureKind.PROVIDER_REJECTION,
                    "Zhihu rejected the quota request");
        if (envelope.data == null || envelope.data.size() > 100) return invalid();
        java.util.List<Quota> quotas = new java.util.ArrayList<>(envelope.data.size());
        for (WireQuota item : envelope.data) {
            if (item == null
                    || item.apiId == null
                    || item.apiId.isEmpty()
                    || item.apiName == null
                    || item.apiName.isEmpty()
                    || item.totalQuota == null
                    || item.totalUsed == null
                    || item.remainingQuota == null
                    || item.totalQuota < 0
                    || item.totalUsed < 0
                    || item.remainingQuota < 0) return invalid();
            quotas.add(
                    new Quota(
                            item.apiId,
                            item.apiName,
                            item.totalQuota,
                            item.totalUsed,
                            item.remainingQuota));
        }
        return QueryAttempt.branch("listed", new QuotaPage(quotas), Receipt.empty());
    }

    private static QueryAttempt<QuotaPage> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid account quota response");
    }

    private static QueryAttempt<QuotaPage> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new QuotaPage(java.util.Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<QuotaPage> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
