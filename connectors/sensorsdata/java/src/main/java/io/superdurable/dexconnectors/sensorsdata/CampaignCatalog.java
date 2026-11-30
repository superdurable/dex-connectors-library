// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sensorsdata;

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

/** The Sensors Data campaign query and its operation-specific Dex Step configuration. */
public final class CampaignCatalog {
    private static final String CONNECTOR = "sensorsdata";
    private static final String OPERATION = "listCampaigns";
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

    private CampaignCatalog() {}

    /** Select one page of campaigns. */
    public static final class ListCampaignsInput {
        /** Zero-based page number from zero through 100000. */
        public final long pageNum;

        /** Page size from 1 through 1000. Zero selects 20. */
        public final long pageSize;

        /** Select the campaign page to request. */
        @JsonCreator
        public ListCampaignsInput(
                @JsonProperty("pageNum") long pageNum, @JsonProperty("pageSize") long pageSize) {
            this.pageNum = pageNum;
            this.pageSize = pageSize;
        }
    }

    /** Concrete Dex Step input for a campaign result. */
    public static final class ListCampaignsResult extends QueryResult<ListCampaignsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListCampaignsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListCampaignsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the campaign query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListCampaignsInput, ListCampaignsOutput, ListCampaignsResult>
                    newListCampaignsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListCampaignsInput, ListCampaignsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListCampaignsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Sensors Data connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListCampaignsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListCampaignsOperation fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "sensorsdata".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "Sensors Data connection is missing"));
        if (!"sensorsdata".equals(selected.getProvider()))
            throw new IllegalArgumentException("Sensors Data connection provider differs");
        String base = "";
        String projectName = "";
        long timeout = 10000000000L;
        int limit = 2 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "projectName":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid project name");
                    projectName = value.textValue();
                    break;
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Sensors Data API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() <= 0)
                        throw new IllegalArgumentException("Invalid Sensors Data timeout setting");
                    timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Sensors Data response limit");
                    limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Sensors Data configuration field");
            }
        }
        if (base.isEmpty())
            throw new IllegalArgumentException("Sensors Data deployment origin is required");
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(base).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("sensorsdata", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException(
                                        "Invalid Sensors Data credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new ListCampaignsOperation(
                provider,
                base,
                projectName,
                new ProviderHttpClient(Duration.ofNanos(timeout), policy),
                limit);
    }

    /** Reads one campaign page using bounded responses and a redirect-safe transport. */
    public static final class ListCampaignsOperation
            implements Query<ListCampaignsInput, ListCampaignsOutput> {
        private final CredentialProvider<SecretString> credentials;
        private final ProviderHttpTransport transport;
        private final String endpoint;
        private final String projectName;
        private final int maxResponseBytes;

        /** Use the deployment origin and the timeout and byte limit from the manifest. */
        public ListCampaignsOperation(
                CredentialProvider<SecretString> credentials, String baseUrl, String projectName) {
            this(
                    credentials,
                    baseUrl,
                    projectName,
                    new ProviderHttpClient(
                            Duration.ofSeconds(10),
                            java.net.URI.create(baseUrl).getScheme().equalsIgnoreCase("http")
                                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                    : AddressPolicy.PUBLIC_HTTPS),
                    2097152);
        }

        /** Use a configured provider base URL, transport and positive response size limit. */
        public ListCampaignsOperation(
                CredentialProvider<SecretString> credentials,
                String baseUrl,
                String projectName,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            String origin = ProviderHttp.validateBaseUrl(baseUrl);
            if (!java.net.URI.create(origin).getPath().isEmpty())
                throw new IllegalArgumentException(
                        "Sensors Data requires a deployment origin without a path");
            if (projectName == null || !projectName.matches("[A-Za-z0-9_-]{1,128}"))
                throw new IllegalArgumentException("Invalid Sensors Data project name");
            this.projectName = projectName;
            this.endpoint = origin + "/api/v3/analytics/v1/channel/campaigns/list";
            this.credentials = Objects.requireNonNull(credentials);
            this.transport = Objects.requireNonNull(transport);
            if (maxResponseBytes <= 0) {
                throw new IllegalArgumentException("Sensors Data response limit must be positive");
            }
            this.maxResponseBytes = maxResponseBytes;
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<ListCampaignsOutput> invoke(Call call, ListCampaignsInput input)
                throws InterruptedException {
            SecretString key;
            try {
                key = credentials.resolve(call);
            } catch (IOException | IllegalArgumentException error) {
                key = null;
            }
            if (key == null || !validKey(key.reveal()))
                return failed(
                        "defect", FailureKind.AUTHENTICATION, "Invalid Sensors Data API token");
            if (input == null)
                return failed("defect", FailureKind.VALIDATION, "Missing campaign page");
            long pageNum = input.pageNum;
            long pageSize = input.pageSize == 0 ? 20 : input.pageSize;
            if (pageNum < 0 || pageNum > 100000 || pageSize < 1 || pageSize > 1000)
                return failed(
                        "defect", FailureKind.VALIDATION, "Invalid campaign page number or size");
            byte[] requestBody =
                    ("{\"page_num\":" + pageNum + ",\"page_size\":" + pageSize + "}")
                            .getBytes(java.nio.charset.StandardCharsets.UTF_8);
            StageResponse page =
                    send(
                            ProviderHttpRequest.newBuilder("POST", endpoint)
                                    .header("Accept", "application/json")
                                    .header("Content-Type", "application/json")
                                    .header("Api-Key", key.reveal())
                                    .header("Sensorsdata-Project", projectName)
                                    .body(requestBody)
                                    .build());
            if (page.failure != null) return page.failure;
            try {
                return decodeCampaigns(page.body, pageSize);
            } catch (IOException error) {
                return invalid();
            }
        }

        private StageResponse send(ProviderHttpRequest request) throws InterruptedException {
            try (ProviderHttpResponse response = transport.send(request)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500)
                    return new StageResponse(null, classifyStatus(response));
                byte[] body = response.readBoundedBody(maxResponseBytes);
                if (status != 200)
                    return new StageResponse(
                            null,
                            failed(
                                    "providerRejected",
                                    status == 401
                                            ? FailureKind.AUTHENTICATION
                                            : status == 403
                                                    ? FailureKind.AUTHORIZATION
                                                    : FailureKind.PROVIDER_REJECTION,
                                    "Sensors Data rejected the request"));
                return new StageResponse(body, null);
            } catch (BodyTooLargeException error) {
                return new StageResponse(
                        null,
                        failed(
                                "invalidResponse",
                                FailureKind.RESPONSE_TOO_LARGE,
                                "Sensors Data response exceeded the configured limit"));
            } catch (IOException error) {
                return new StageResponse(
                        null,
                        retry(
                                FailureKind.AVAILABILITY,
                                "Sensors Data request failed",
                                Duration.ZERO));
            }
        }
    }

    private static final class StageResponse {
        final byte[] body;
        final QueryAttempt<ListCampaignsOutput> failure;

        StageResponse(byte[] body, QueryAttempt<ListCampaignsOutput> failure) {
            this.body = body;
            this.failure = failure;
        }
    }

    private static QueryDefinition loadDefinition() {
        String resource = "/META-INF/dex-connectors/sensorsdata/operation-definitions.json";
        try (InputStream input = CampaignCatalog.class.getResourceAsStream(resource)) {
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

    private static QueryAttempt<ListCampaignsOutput> classifyStatus(ProviderHttpResponse response) {
        int status = response.getStatusCode();
        Duration delay =
                ProviderHttp.parseRetryAfter(
                        response.getHeaders().first("Retry-After"), Instant.now());
        if (status == 429)
            return retry(
                    FailureKind.RATE_LIMIT, "Sensors Data rate limited the project request", delay);
        return retry(FailureKind.AVAILABILITY, "Sensors Data is temporarily unavailable", delay);
    }

    private static boolean validKey(String key) {
        return key.length() == 35 && key.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    private static final class CampaignEnvelope {
        public String code;
        public CampaignPage data;
    }

    private static final class CampaignPage {
        public WireCampaign[] campaign_details;
        public JsonNode total_rows;
        public Long total_page;
        public Long page_num;
        public Long page_size;
    }

    private static final class WireCampaign {
        public String campaign_name;
        public Long branch_num;
        public String latest_use_time;
    }

    private static int length(String value) {
        return value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length;
    }

    private static QueryAttempt<ListCampaignsOutput> decodeCampaigns(byte[] body, long pageSize)
            throws IOException {
        CampaignEnvelope envelope =
                JSON.readValue(
                        new String(body, java.nio.charset.StandardCharsets.UTF_8),
                        CampaignEnvelope.class);
        if (envelope == null || envelope.code == null || envelope.code.isEmpty()) return invalid();
        if (!envelope.code.equals("SUCCESS"))
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Sensors Data rejected the campaign query");
        CampaignPage page = envelope.data;
        if (page == null
                || page.total_page == null
                || page.total_page < 0
                || page.page_num == null
                || page.page_num < 0
                || page.page_size == null
                || page.page_size < 1
                || page.page_size > 1000
                || page.total_rows == null) return invalid();
        String decimal = page.total_rows.asText();
        if (!decimal.matches("[+-]?[0-9]+")) return invalid();
        long total;
        try {
            total = Long.parseLong(decimal);
        } catch (NumberFormatException overflow) {
            return invalid();
        }
        if (total < 0 || (page.campaign_details != null && page.campaign_details.length > pageSize))
            return invalid();
        java.util.List<ListCampaignsOutput.Campaign> campaigns = new java.util.ArrayList<>();
        if (page.campaign_details != null)
            for (WireCampaign campaign : page.campaign_details) {
                if (campaign == null
                        || campaign.campaign_name == null
                        || campaign.campaign_name.isEmpty()
                        || length(campaign.campaign_name) > 1024
                        || campaign.branch_num == null
                        || campaign.branch_num < 0) return invalid();
                String latest = campaign.latest_use_time == null ? "" : campaign.latest_use_time;
                if (length(latest) > 64) return invalid();
                campaigns.add(
                        new ListCampaignsOutput.Campaign(
                                campaign.campaign_name, campaign.branch_num, latest));
            }
        return QueryAttempt.branch(
                "listed",
                new ListCampaignsOutput(
                        campaigns, total, page.total_page, page.page_num, page.page_size),
                Receipt.empty());
    }

    private static QueryAttempt<ListCampaignsOutput> invalid() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid campaign response");
    }

    private static QueryAttempt<ListCampaignsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListCampaignsOutput(java.util.Collections.emptyList(), 0, 0, 0, 0),
                Receipt.empty(),
                new Failure(kind, CONNECTOR, OPERATION, message));
    }

    private static QueryAttempt<ListCampaignsOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, CONNECTOR, OPERATION, message), delay);
    }
}
