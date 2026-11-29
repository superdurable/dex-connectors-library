// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tushare;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Tushare read-only queries. */
public final class TushareClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://api.tushare.pro";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public TushareClient(CredentialProvider<SecretString> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    private TushareClient(String baseUrl, CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                baseUrl,
                new ProviderHttpClient(Duration.ofSeconds(10), policy(baseUrl)),
                65536);
    }

    private static AddressPolicy policy(String baseUrl) {
        return ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl)
                        .startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS;
    }

    TushareClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0 || maxResponseBytes > (16 << 20))
            throw new IllegalArgumentException("Invalid Tushare endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static TushareClient fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, DEFAULT_BASE_URL);
    }

    static TushareClient fromProject(LoadedProject project, String connectionName, String baseUrl) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "tushare".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Tushare connection is missing"));
        if (!"tushare".equals(selected.getProvider()))
            throw new IllegalArgumentException("Tushare connection provider differs");
        long timeout = 10_000_000_000L;
        int limit = 65536;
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
                        throw new IllegalArgumentException("Invalid Tushare timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Tushare response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Tushare configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("tushare", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("token").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("token").textValue());
                        },
                        null);
        return new TushareClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Look up one Chinese exchange trading date. */
    public Query<GetTradingDayInput, GetTradingDayOutput> getTradingDay() {
        return new TradingDayQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Tushare operation definition", error);
        }
    }

    String token(Call call) throws CredentialFailure, InterruptedException {
        SecretString account;
        try {
            account = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (account == null || !account.reveal().matches("[!-~]{1,1024}"))
            throw new CredentialFailure();
        return account.reveal();
    }

    ProviderHttpResponse lookup(GetTradingDayInput input, String token)
            throws IOException, InterruptedException {
        com.fasterxml.jackson.databind.node.ObjectNode body = JSON.createObjectNode();
        body.put("api_name", "trade_cal").put("token", token);
        body.putObject("params")
                .put("exchange", input.exchange)
                .put("start_date", input.date)
                .put("end_date", input.date);
        body.put("fields", "exchange,cal_date,is_open,pretrade_date");
        return transport.send(
                ProviderHttpRequest.newBuilder("POST", baseUrl + "/")
                        .header("Accept", "application/json")
                        .header("Content-Type", "application/json")
                        .body(JSON.writeValueAsBytes(body))
                        .build());
    }

    static final class CredentialFailure extends IOException {}

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                TushareClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/tushare/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Tushare resource", e);
        }
    }
}
