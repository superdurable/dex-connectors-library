// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.googleforms.FormsModels.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.net.URLEncoder;
import java.time.*;
import java.util.*;
import java.util.function.*;
import java.util.regex.Pattern;

/**
 * Read Google Forms and submissions with a shared transport and per-attempt renewable credentials.
 */
public final class FormsClient {
    private static final ObjectMapper JSON = new ObjectMapper();
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private static final JsonNode AUTH = resource("refresh-authorization.json");
    private static final String ORIGIN = "https://forms.googleapis.com";
    private static final Pattern ID = Pattern.compile("[A-Za-z0-9_-]{1,256}");
    private final String endpoint;
    private final long limit;
    private final int defaultSize;
    private final ProviderHttpTransport transport;
    private final CredentialProvider<FormsCredentials> credentials;
    private final ManifestCredentialRefreshDriver<FormsCredentials> refresh;

    /**
     * Supply the Forms origin, byte and page limits, credential source and transport. Zero limits
     * use manifest defaults.
     */
    public FormsClient(
            String endpoint,
            long maxResponseBytes,
            int responsePageSize,
            CredentialProvider<FormsCredentials> credentials,
            ProviderHttpTransport transport) {
        this.endpoint =
                ProviderHttp.validateBaseUrl(endpoint.isEmpty() ? ORIGIN : endpoint) + "/v1/forms";
        if (maxResponseBytes < 0 || responsePageSize < 0 || responsePageSize > 1000)
            throw new IllegalArgumentException("Invalid Google Forms limits");
        limit = maxResponseBytes == 0 ? 1048576 : maxResponseBytes;
        defaultSize = responsePageSize == 0 ? 50 : responsePageSize;
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        refresh =
                new ManifestCredentialRefreshDriver<>(
                        "Google Forms",
                        AUTH,
                        FormsCredentials.FIELDS,
                        transport,
                        java.util.Collections.emptyMap(),
                        Instant::now);
    }

    /** Bind a named Google Forms connection in Dex Web and its project-managed token refresh. */
    public static FormsClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration config =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                e ->
                                        "google-forms".equals(e.getConnectorId())
                                                && name.equals(e.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "Google Forms connection is missing"));
        if (!"google".equals(config.getProvider()))
            throw new IllegalArgumentException("Google Forms provider differs");
        String endpoint = ORIGIN;
        long limit = 0;
        int size = 0;
        Iterator<Map.Entry<String, JsonNode>> fields = config.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "endpoint":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Forms endpoint");
                    if (!value.textValue().isEmpty()) endpoint = value.textValue();
                    break;
                case "maxResponseBytes":
                case "responsePageSize":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Forms limit");
                    if (field.getKey().equals("maxResponseBytes")) limit = value.longValue();
                    else size = Math.toIntExact(value.longValue());
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Forms setting");
            }
        }
        AddressPolicy policy =
                endpoint.regionMatches(true, 0, "http://", 0, 7)
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        return new FormsClient(
                endpoint,
                limit,
                size,
                FormsCredentials.fromProject(project, name),
                new ProviderHttpClient(Duration.ofSeconds(25), policy));
    }

    static boolean validId(String value) {
        return value != null && ID.matcher(value).matches();
    }

    private interface Decode<O> {
        O read(byte[] body) throws IOException;
    }

    private static final class Selection<O> {
        final String path, id;
        final Decode<O> decoder;

        Selection(String path, String id, Decode<O> decoder) {
            this.path = path;
            this.id = id;
            this.decoder = decoder;
        }
    }

    private static JsonNode resource(String name) {
        try (InputStream input =
                FormsClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/google/forms/" + name)) {
            return JSON.readTree(Objects.requireNonNull(input));
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Google Forms package", invalid);
        }
    }

    private static QueryDefinition definition(String name) {
        try {
            QueryDefinition d = JSON.treeToValue(DEFINITIONS.required(name), QueryDefinition.class);
            d.validate();
            return d;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Google Forms definition", invalid);
        }
    }

    private static void requireId(String id) {
        if (!validId(id)) throw new IllegalArgumentException("Invalid Google Forms identifier");
    }

    private static String escape(String value) {
        try {
            return URLEncoder.encode(value, "UTF-8").replace("*", "%2A").replace("%7E", "~");
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }

    /** Bind the getForm Query to this Google Forms client. */
    public Query<GetFormInput, Form> getForm() {
        return new Read<>(
                "getForm",
                "found",
                () ->
                        new Form(
                                "",
                                "",
                                "",
                                "",
                                "",
                                "",
                                "",
                                false,
                                "",
                                null,
                                Collections.emptyList()),
                v -> {
                    requireId(v.formId);
                    return new Selection<>(
                            "/" + v.formId, v.formId, body -> FormsProjection.form(body, v.formId));
                });
    }

    /** Bind the getResponse Query to this Google Forms client. */
    public Query<GetResponseInput, FormResponse> getResponse() {
        return new Read<>(
                "getResponse",
                "found",
                () ->
                        new FormResponse(
                                "",
                                "",
                                null,
                                Rfc3339NanoTimestamp.ZERO,
                                "",
                                null,
                                Collections.emptyList()),
                v -> {
                    requireId(v.formId);
                    requireId(v.responseId);
                    return new Selection<>(
                            "/" + v.formId + "/responses/" + v.responseId,
                            v.responseId,
                            body -> FormsProjection.response(body, v.formId, v.responseId));
                });
    }

    /** Bind the listResponses Query to this Google Forms client. */
    public Query<ListResponsesInput, ResponsePage> listResponses() {
        return new Read<>(
                "listResponses",
                "listed",
                () -> new ResponsePage("", Collections.emptyList(), ""),
                v -> {
                    requireId(v.formId);
                    long size = v.pageSize == 0 ? defaultSize : v.pageSize;
                    if (size < 1
                            || size > 1000
                            || v.pageToken.getBytes(java.nio.charset.StandardCharsets.UTF_8).length
                                    > 4096
                            || v.pageToken.chars().anyMatch(c -> c <= 32 || c == 127)
                            || v.submittedAfter != null && v.submittedAtOrAfter != null)
                        throw new IllegalArgumentException("Invalid Forms page selection");
                    String filter = "";
                    Rfc3339NanoTimestamp time =
                            v.submittedAfter != null ? v.submittedAfter : v.submittedAtOrAfter;
                    if (time != null) {
                        String utc = FormsProjection.utc(time).toWire();
                        if (!utc.matches("[0-9]{4}-.*") || utc.startsWith("0000-"))
                            throw new IllegalArgumentException("Invalid Google Forms filter year");
                        filter =
                                "filter="
                                        + escape(
                                                "timestamp "
                                                        + (v.submittedAfter != null ? ">" : ">=")
                                                        + " "
                                                        + utc)
                                        + "&";
                    }
                    String path =
                            "/"
                                    + v.formId
                                    + "/responses?"
                                    + filter
                                    + "pageSize="
                                    + size
                                    + (v.pageToken.isEmpty()
                                            ? ""
                                            : "&pageToken=" + escape(v.pageToken));
                    return new Selection<>(
                            path, v.formId, body -> FormsProjection.page(body, v.formId, size));
                });
    }

    private final class Read<I, O> implements Query<I, O> {
        final String name, branch;
        final QueryDefinition definition;
        final Supplier<O> empty;
        final Function<I, Selection<O>> select;

        Read(String name, String branch, Supplier<O> empty, Function<I, Selection<O>> select) {
            this.name = name;
            this.branch = branch;
            this.empty = empty;
            this.select = select;
            definition = FormsClient.definition(name);
        }

        public QueryDefinition definition() {
            return definition;
        }

        QueryAttempt<O> failed(String branch, FailureKind kind, String reason, Receipt receipt) {
            return QueryAttempt.branch(
                    branch, empty.get(), receipt, new Failure(kind, "google-forms", name, reason));
        }

        QueryAttempt<O> retry(FailureKind kind, Duration delay) {
            return QueryAttempt.retry(
                    new Failure(
                            kind, "google-forms", name, "Google Forms request could not complete"),
                    delay);
        }

        public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            Selection<O> selected;
            try {
                selected = select.apply(input);
            } catch (IllegalArgumentException | DateTimeException invalid) {
                return failed(
                        "defect",
                        FailureKind.VALIDATION,
                        "Invalid Google Forms input",
                        Receipt.empty());
            }
            FormsCredentials keys;
            try {
                keys = Credentials.resolveCredential(credentials, call, refresh);
            } catch (IOException | RuntimeException invalid) {
                keys = null;
            }
            if (keys == null || !keys.canRead())
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Google Forms credentials are unavailable",
                        Receipt.empty());
            FormsCredentials initial = keys;
            for (int i = 0; i < 2; i++) {
                ProviderHttpRequest request =
                        ProviderHttpRequest.newBuilder("GET", endpoint + selected.path)
                                .header("Accept", "application/json")
                                .header("Authorization", "Bearer " + keys.accessToken.reveal())
                                .build();
                int status;
                byte[] body;
                Duration delay;
                String requestId;
                try (ProviderHttpResponse response = transport.send(request)) {
                    status = response.getStatusCode();
                    requestId = response.getHeaders().first("X-Goog-Request-Id");
                    if (requestId == null || requestId.isEmpty())
                        requestId = response.getHeaders().first("X-Request-Id");
                    if (requestId == null
                            || (keys.containsSecret(requestId)
                                    || initial.containsSecret(requestId))) requestId = "";
                    delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    try {
                        body =
                                response.readBoundedBody(
                                        Math.max(limit, ProviderHttp.MAX_ERROR_BODY_BYTES));
                    } catch (BodyTooLargeException tooLarge) {
                        body = null;
                    }
                } catch (IOException unavailable) {
                    return retry(FailureKind.TRANSPORT, Duration.ZERO);
                }
                boolean success = status >= 200 && status < 300;
                String object =
                        success
                                        && body != null
                                        && body.length <= limit
                                        && !keys.containsSecret(selected.id)
                                        && !initial.containsSecret(selected.id)
                                ? selected.id
                                : "";
                Receipt receipt =
                        new Receipt(
                                call.getId(),
                                "google-forms",
                                Rfc3339NanoTimestamp.now(),
                                call.getIdempotencyKey(),
                                object,
                                requestId,
                                Collections.emptyMap());
                if (success) {
                    if (body == null || body.length > limit)
                        return failed(
                                "invalidResponse",
                                FailureKind.RESPONSE_TOO_LARGE,
                                "Google Forms response exceeds the byte limit",
                                receipt);
                    try {
                        O value = selected.decoder.read(body);
                        JsonNode rendered = JSON.valueToTree(value);
                        if (containsSecret(rendered, keys)
                                || (keys != initial && containsSecret(rendered, initial)))
                            throw FormsWire.invalid();
                        return QueryAttempt.branch(branch, value, receipt);
                    } catch (IOException | IllegalArgumentException | DateTimeException malformed) {
                        return failed(
                                "invalidResponse",
                                FailureKind.PROTOCOL,
                                "Google Forms returned an invalid resource",
                                receipt);
                    }
                }
                if (status == 401
                        && i == 0
                        && credentials instanceof RejectedCredentialRefreshingProvider) {
                    try {
                        FormsCredentials fresh =
                                Credentials.resolveCredentialAfterRejection(
                                        credentials, call, refresh);
                        if (fresh != null && fresh.canRead()) {
                            keys = fresh;
                            continue;
                        }
                    } catch (IOException | RuntimeException ignored) {
                        /* Preserve the original 401 if renewal cannot supply a token. */
                    }
                }
                boolean quota = status == 429 || status == 403 && quotaReason(body);
                if (quota || status == 408 || status >= 500)
                    return retry(quota ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY, delay);
                FailureKind kind =
                        status == 401
                                ? FailureKind.AUTHENTICATION
                                : status == 403
                                        ? FailureKind.AUTHORIZATION
                                        : status == 404
                                                ? FailureKind.NOT_FOUND
                                                : status == 409
                                                        ? FailureKind.CONFLICT
                                                        : FailureKind.PROVIDER_REJECTION;
                return failed(
                        status == 404 ? "notFound" : "providerRejected",
                        kind,
                        "Google Forms rejected the read",
                        receipt);
            }
            throw new IllegalStateException("Google Forms refresh exceeded one retry");
        }
    }

    private static boolean containsSecret(JsonNode node, FormsCredentials keys) {
        if (node.isTextual()) return keys.containsSecret(node.textValue());
        for (Iterator<String> names = node.fieldNames(); names.hasNext(); )
            if (keys.containsSecret(names.next())) return true;
        for (JsonNode child : node) if (containsSecret(child, keys)) return true;
        return false;
    }

    private static boolean quotaReason(byte[] body) {
        if (body == null) return false;
        try {
            JsonNode value = JSON.readTree(body);
            if (value == null) return false;
            for (String pointer :
                    Arrays.asList(
                            "/error/status", "/error/details/0/reason", "/error/errors/0/reason")) {
                String reason = value.at(pointer).asText("");
                if (Arrays.asList(
                                "RATE_LIMIT_EXCEEDED", "rateLimitExceeded", "userRateLimitExceeded")
                        .contains(reason)) return true;
            }
        } catch (IOException ignored) {
            /* A malformed error body leaves HTTP status as the only classification. */
        }
        return false;
    }
}
