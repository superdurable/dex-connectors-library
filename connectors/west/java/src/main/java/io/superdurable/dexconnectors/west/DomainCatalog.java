// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.west;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;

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

/** The West.cn domain query and its operation-specific Dex Step configuration. */
public final class DomainCatalog {
    private static final String CONNECTOR = "west";
    private static final String DEFAULT_ORIGIN = "https://api.west.cn";
    private static final String OPERATION = "listDomains";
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

    private DomainCatalog() {}

    /** Reseller credentials resolved afresh for each domain request. */
    public static final class Credentials {
        private final String username;
        private final SecretString apiPassword;

        /** Bind the account username and its secret API password. */
        public Credentials(String username, SecretString apiPassword) {
            this.username = Objects.requireNonNull(username);
            this.apiPassword = Objects.requireNonNull(apiPassword);
        }
    }

    /** Select one page of domains. */
    public static final class ListDomainsInput {
        /** One-based page number up to 1,000,000. Zero selects the first page. */
        public final long page;

        /** Page size from 1 through 100. Zero selects 20. */
        public final long limit;

        /** Select the domain page to request. */
        @JsonCreator
        public ListDomainsInput(
                @JsonProperty("page") long page, @JsonProperty("limit") long limit) {
            this.page = page;
            this.limit = limit;
        }
    }

    /** Concrete Dex Step input for a domain result. */
    public static final class ListDomainsResult extends QueryResult<ListDomainsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListDomainsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListDomainsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the domain query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListDomainsInput, ListDomainsOutput, ListDomainsResult>
                    newListDomainsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListDomainsInput, ListDomainsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListDomainsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("West.cn connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListDomainsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListDomainsOperation fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "west".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("West.cn connection is missing"));
        if (!"west".equals(selected.getProvider()))
            throw new IllegalArgumentException("West.cn connection provider differs");
        String base = DEFAULT_ORIGIN;
        long timeout = 10000000000L;
        int limit = 2 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid West.cn API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid West.cn timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid West.cn response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown West.cn configuration field");
            }
        }
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(base).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("west", connectionName),
                        material -> {
                            JsonNode user = material.get("username");
                            JsonNode password = material.get("api_password");
                            if (material.size() != 2
                                    || user == null
                                    || !user.isTextual()
                                    || password == null
                                    || !password.isTextual())
                                throw new IllegalArgumentException("Invalid West.cn credentials");
                            return new Credentials(
                                    user.textValue(), new SecretString(password.textValue()));
                        },
                        null);
        return new ListDomainsOperation(
                provider, base, new ProviderHttpClient(Duration.ofNanos(timeout), policy), limit);
    }

    /** Reads one domain page using bounded responses and a redirect-safe transport. */
    public static final class ListDomainsOperation
            implements Query<ListDomainsInput, ListDomainsOutput> {
        private final CredentialProvider<Credentials> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;
        private final java.time.Clock clock;

        /**
         * Read domains from the West.cn public API using the manifest timeout and response limit.
         */
        public ListDomainsOperation(CredentialProvider<Credentials> credentials) {
            this(credentials, DEFAULT_ORIGIN);
        }

        /** Use the deployment origin and the timeout and byte limit from the manifest. */
        public ListDomainsOperation(CredentialProvider<Credentials> credentials, String baseUrl) {
            this(
                    credentials,
                    baseUrl,
                    new ProviderHttpClient(
                            Duration.ofSeconds(10),
                            java.net.URI.create(baseUrl).getScheme().equalsIgnoreCase("http")
                                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                    : AddressPolicy.PUBLIC_HTTPS),
                    2097152);
        }

        /** Use a configured provider base URL, transport and positive response size limit. */
        public ListDomainsOperation(
                CredentialProvider<Credentials> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this(credentials, baseUrl, transport, maxResponseBytes, java.time.Clock.systemUTC());
        }

        ListDomainsOperation(
                CredentialProvider<Credentials> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes,
                java.time.Clock clock) {
            this.clock = Objects.requireNonNull(clock);
            String origin = ProviderHttp.validateBaseUrl(baseUrl);
            if (!java.net.URI.create(origin).getPath().isEmpty())
                throw new IllegalArgumentException(
                        "West.cn requires a deployment origin without a path");
            this.endpoint = origin;
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("West.cn response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ListDomainsOutput> invoke(Call call, ListDomainsInput input)
                throws InterruptedException {
            Credentials key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | RuntimeException error) {
                key = null;
            }
            if (key == null || !validKey(key.username) || !validKey(key.apiPassword.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid West.cn API token");
            long page = input.page == 0 ? 1 : input.page;
            long limit = input.limit == 0 ? 20 : input.limit;
            if (page < 1 || page > 1000000 || limit < 1 || limit > 100)
                return failed(
                        "defect", FailureKind.VALIDATION, "Invalid domain page number or size");
            String timestamp = Long.toString(clock.millis());
            String signature = sign(key, timestamp);
            String url =
                    endpoint
                            + "/api/v2/domain/?act=getdomains&limit="
                            + limit
                            + "&page="
                            + page
                            + "&time="
                            + timestamp
                            + "&token="
                            + signature
                            + "&username="
                            + ProviderHttp.encodeFormComponent(key.username);
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder("GET", url)
                            .header("Accept", "application/json")
                            .build();
            return readPage(request, limit);
        }

        private QueryAttempt<ListDomainsOutput> readPage(ProviderHttpRequest request, long limit)
                throws InterruptedException {
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return classifyStatus(response);
                byte[] body = response.readBoundedBody(maxResponseBytes);
                if (status != 200) {
                    FailureKind kind =
                            status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : status == 403
                                            ? FailureKind.AUTHORIZATION
                                            : FailureKind.PROVIDER_REJECTION;
                    return failed("providerRejected", kind, "West.cn rejected the request");
                }
                try {
                    return decodeDomains(body, limit);
                } catch (IOException malformed) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "West.cn response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "West.cn request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/west/operation-definitions.json";
        try (InputStream input = DomainCatalog.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ListDomainsOutput> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, "West.cn rate limited the domain request", delay);
        return retry(FailureKind.AVAILABILITY, "West.cn is temporarily unavailable", delay);
    }

    private static boolean validKey(String value) {
        return !value.isEmpty()
                && length(value) <= 512
                && !hasEdgeSpace(value)
                && value.codePoints().noneMatch(c -> c <= 32 || c == 127);
    }

    private static String sign(Credentials credentials, String timestamp) {
        try {
            java.security.MessageDigest digest = java.security.MessageDigest.getInstance("MD5");
            digest.update(credentials.username.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            digest.update(
                    credentials
                            .apiPassword
                            .reveal()
                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
            byte[] signed =
                    digest.digest(timestamp.getBytes(java.nio.charset.StandardCharsets.US_ASCII));
            StringBuilder signature = new StringBuilder(32);
            for (byte value : signed) {
                signature.append(Character.forDigit((value & 0xff) >>> 4, 16));
                signature.append(Character.forDigit(value & 15, 16));
            }
            return signature.toString();
        } catch (java.security.NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException("West.cn request signing is unavailable", unavailable);
        }
    }

    private static final class DirectoryResponse {
        public Long result;
        public DomainPage data;
    }

    private static final class DomainPage {
        public WireDomain[] items;
        public long pageno;
        public long totalpages;
        public long total;
    }

    private static final class WireDomain {
        public String domain;
        public String expdate;
    }

    private static int length(String value) {
        return value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length;
    }

    private static boolean hasEdgeSpace(String key) {
        return isProviderSpace(key.codePointAt(0))
                || isProviderSpace(key.codePointBefore(key.length()));
    }

    private static boolean isProviderSpace(int codePoint) {
        return (codePoint >= 9 && codePoint <= 13)
                || codePoint == 0x85
                || Character.isSpaceChar(codePoint);
    }

    private static final java.nio.charset.Charset GB18030 =
            java.nio.charset.Charset.forName("GB18030");
    private static final java.util.regex.Pattern GB18030_EXTENSIONS =
            java.util.regex.Pattern.compile("[\uE000-\uF8FF\uFE10-\uFE19\u9FB4-\u9FBB\u1E3F]");

    static String decodeProviderText(byte[] body) {
        // West's two-byte GBK permits a single-byte euro and excludes GB18030 extension characters.
        java.io.ByteArrayOutputStream bytes = new java.io.ByteArrayOutputStream(body.length);
        for (int index = 0; index < body.length; index++) {
            int lead = body[index] & 255;
            if (lead < 128) bytes.write(lead);
            else if (lead == 128) {
                bytes.write(0xa2);
                bytes.write(0xe3);
            } else {
                int trail = index + 1 < body.length ? body[index + 1] & 255 : 0;
                if (lead == 255 || trail < 0x40 || trail >= 0xff || trail == 0x7f)
                    bytes.write(0xff);
                else {
                    index++;
                    boolean space = lead == 0xa3 && trail == 0xa0;
                    bytes.write(space ? 0xa1 : lead);
                    bytes.write(space ? 0xa1 : trail);
                }
            }
        }
        return GB18030_EXTENSIONS.matcher(new String(bytes.toByteArray(), GB18030)).replaceAll("�");
    }

    private static QueryAttempt<ListDomainsOutput> decodeDomains(byte[] body, long limit)
            throws IOException {
        DirectoryResponse response =
                JSON.readValue(decodeProviderText(body), DirectoryResponse.class);
        if (response == null || response.result == null) return invalid();
        if (response.result != 200)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "West.cn rejected the domain-list request");
        DomainPage data = response.data;
        if (data == null
                || data.pageno < 0
                || data.totalpages < 0
                || data.total < 0
                || data.items != null && data.items.length > limit) return invalid();
        java.util.List<ListDomainsOutput.Domain> domains = new java.util.ArrayList<>();
        if (data.items != null)
            for (WireDomain item : data.items) {
                if (item == null
                        || item.domain == null
                        || item.domain.isEmpty()
                        || length(item.domain) > 253
                        || hasEdgeSpace(item.domain)
                        || item.expdate == null
                        || item.expdate.isEmpty()
                        || length(item.expdate) > 64) return invalid();
                domains.add(new ListDomainsOutput.Domain(item.domain, item.expdate));
            }
        return QueryAttempt.branch(
                "listed",
                new ListDomainsOutput(domains, data.pageno, data.totalpages, data.total),
                Receipt.empty());
    }

    private static QueryAttempt<ListDomainsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid domain response");
    }

    private static QueryAttempt<ListDomainsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListDomainsOutput(java.util.Collections.emptyList(), 0, 0, 0),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ListDomainsOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
