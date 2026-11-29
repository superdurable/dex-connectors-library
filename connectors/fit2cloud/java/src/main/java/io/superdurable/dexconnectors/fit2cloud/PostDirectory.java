// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fit2cloud;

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

/** The Halo post query and its operation-specific Dex Step configuration. */
public final class PostDirectory {
    private static final String CONNECTOR = "fit2cloud";
    private static final String OPERATION = "listPosts";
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

    private PostDirectory() {}

    /** Select one post page. */
    public static final class ListPostsInput {
        /** page is the one-based article page number. */
        public final long page;

        /** pageSize is the number of articles requested, from 1 to 100. */
        public final long pageSize;

        /** Restore ListPostsInput from Dex wire fields. */
        @JsonCreator
        public ListPostsInput(
                @JsonProperty("page") long page, @JsonProperty("pageSize") long pageSize) {
            this.page = page;
            this.pageSize = pageSize;
        }
    }

    /** Concrete Dex Step input for a post result. */
    public static final class ListPostsResult extends QueryResult<ListPostsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListPostsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListPostsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the post query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListPostsInput, ListPostsOutput, ListPostsResult>
                    newListPostsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListPostsInput, ListPostsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListPostsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Halo connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListPostsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListPostsOperation fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "fit2cloud".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Halo connection is missing"));
        if (!"fit2cloud".equals(selected.getProvider()))
            throw new IllegalArgumentException("Halo connection provider differs");
        String base = "";
        long timeout = 10000000000L;
        int limit = 2 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Halo API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Halo timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Halo response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Halo configuration field");
            }
        }
        if (base.isEmpty())
            throw new IllegalArgumentException("Halo deployment origin is required");
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(base).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("fit2cloud", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid Halo credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new ListPostsOperation(
                provider, base, new ProviderHttpClient(Duration.ofNanos(timeout), policy), limit);
    }

    /** Reads one post list using bounded responses and a redirect-safe transport. */
    public static final class ListPostsOperation implements Query<ListPostsInput, ListPostsOutput> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final int maxResponseBytes;

        /** Use the deployment origin and the timeout and byte limit from the manifest. */
        public ListPostsOperation(CredentialProvider<SecretString> credentials, String baseUrl) {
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
        public ListPostsOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            String origin = ProviderHttp.validateBaseUrl(baseUrl);
            if (!java.net.URI.create(origin).getPath().isEmpty())
                throw new IllegalArgumentException(
                        "Halo requires a deployment origin without a path");
            this.endpoint = origin;
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("Halo response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ListPostsOutput> invoke(Call call, ListPostsInput input)
                throws InterruptedException {
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed("defect", FailureKind.AUTHENTICATION, "Invalid Halo API token");
            long page = input.page == 0 ? 1 : input.page,
                    size = input.pageSize == 0 ? 20 : input.pageSize;
            if (page < 1 || page > 50000 || size < 1 || size > 100)
                return failed("defect", FailureKind.VALIDATION, "Invalid Halo pagination");
            ProviderHttpRequest request =
                    ProviderHttpRequest.newBuilder(
                                    "GET",
                                    endpoint
                                            + "/apis/content.halo.run/v1alpha1/posts?page="
                                            + page
                                            + "&size="
                                            + size)
                            .header("Authorization", "Bearer " + key.reveal())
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
                            "Halo rejected the request");
                try {
                    return decodePage(body, page, size);
                } catch (IOException invalidBody) {
                    return invalid();
                }
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Halo response exceeded the configured limit");
            } catch (IOException interrupted) {
                return retry(FailureKind.AVAILABILITY, "Halo request failed", Duration.ZERO);
            }
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/fit2cloud/operation-definitions.json";
        try (InputStream input = PostDirectory.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ListPostsOutput> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(FailureKind.RATE_LIMIT, "Halo rate limited the request", delay);
        return retry(FailureKind.AVAILABILITY, "Halo is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return key.startsWith("pat_")
                && key.length() <= 512
                && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class PostPage {
        public ProviderPost[] items;
        public Boolean hasNext;
        public long page;
        public long size;
        public long total;
    }

    private static final class ProviderPost {
        public Metadata metadata;
        public Specification spec;
    }

    private static final class Metadata {
        public String name;
    }

    private static final class Specification {
        public String title;
        public String slug;
        public boolean publish;
        public String visible;
    }

    private static QueryAttempt<ListPostsOutput> decodePage(byte[] body, long page, long size)
            throws IOException {
        PostPage response = JSON.readValue(body, PostPage.class);
        if (response == null
                || response.items == null
                || response.hasNext == null
                || response.page != page
                || response.size != size
                || response.total < 0
                || response.items.length > size
                || (response.hasNext && page == 50000)) return invalid();
        java.util.List<ListPostsOutput.PostSummary> posts =
                new java.util.ArrayList<>(response.items.length);
        for (ProviderPost post : response.items) {
            if (post == null || post.metadata == null || post.spec == null) return invalid();
            String name = post.metadata.name,
                    title = post.spec.title,
                    slug = post.spec.slug,
                    visible = post.spec.visible;
            if (!fits(name, 512)
                    || !fits(title, 1024)
                    || !fits(slug, 1024)
                    || hasEdgeSpace(slug)
                    || !java.util.Arrays.asList("PUBLIC", "INTERNAL", "PRIVATE").contains(visible))
                return invalid();
            posts.add(
                    new ListPostsOutput.PostSummary(name, title, slug, post.spec.publish, visible));
        }
        return QueryAttempt.branch(
                "listed",
                new ListPostsOutput(posts, response.hasNext ? page + 1 : 0),
                Receipt.empty());
    }

    private static boolean fits(String text, int maximum) {
        return text != null && !text.isEmpty() && length(text) <= maximum;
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

    private static QueryAttempt<ListPostsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid post response");
    }

    private static QueryAttempt<ListPostsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListPostsOutput(java.util.Collections.emptyList(), 0),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ListPostsOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
