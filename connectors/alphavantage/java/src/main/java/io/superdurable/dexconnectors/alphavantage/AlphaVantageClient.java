// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for AlphaVantage market data Queries. */
public final class AlphaVantageClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;
    private final String baseUrl;

    /**
     * Bind a call-time credential source and transport. The response bound is in bytes.
     *
     * @param credentials Resolves the provider API key at each call.
     * @param transport Bounded provider transport.
     * @param maxResponseBytes Positive maximum size of a response body in bytes.
     * @param baseUrl AlphaVantage API root for this environment.
     */
    public AlphaVantageClient(
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes,
            String baseUrl) {
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl).replaceAll("/+$", "");
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /**
     * Load the connection's settings and bind its project credential provider.
     *
     * @param project Loaded Dex project configuration snapshot.
     * @param connectionName Named AlphaVantage connection in the project.
     * @return Client that resolves the current stored secret for each request.
     */
    public static AlphaVantageClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "alphavantage".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "AlphaVantage connection is missing"));
        if (!"alphavantage".equals(selected.getProvider()))
            throw new IllegalArgumentException("AlphaVantage connection provider differs");
        long timeout = 15000000000L;
        long limit = 1048576;
        String baseUrl = "https://www.alphavantage.co";
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid AlphaVantage base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid AlphaVantage timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid AlphaVantage response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown AlphaVantage configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("alphavantage", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("api_key").isTextual())
                                throw new IllegalArgumentException(
                                        "invalid Alpha Vantage credential fields");
                            return new SecretString(material.get("api_key").textValue());
                        },
                        null);
        return new AlphaVantageClient(
                provider,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit,
                baseUrl);
    }

    /**
     * Read the latest quote for a ticker.
     *
     * @return Query bound to this connection.
     */
    public Query<StockInput, GlobalQuoteOutput> getGlobalQuote() {
        return new MarketQuery<>(
                this,
                "getGlobalQuote",
                input -> input != null && validSymbol(input.symbol),
                input -> parameters("GLOBAL_QUOTE", "symbol", input.symbol),
                true,
                new GlobalQuoteOutput("", "", ""),
                (input, d) -> MarketData.quote(d));
    }

    /**
     * Read compact daily prices for a ticker.
     *
     * @return Query bound to this connection.
     */
    public Query<StockInput, DailySeriesOutput> getTimeSeriesDaily() {
        return new MarketQuery<>(
                this,
                "getTimeSeriesDaily",
                input -> input != null && validSymbol(input.symbol),
                input ->
                        parameters(
                                "TIME_SERIES_DAILY",
                                "outputsize",
                                "compact",
                                "symbol",
                                input.symbol),
                true,
                new DailySeriesOutput("", Collections.emptyList()),
                (input, d) -> MarketData.daily(d, input.symbol));
    }

    /**
     * Search ticker symbols by keyword.
     *
     * @return Query bound to this connection.
     */
    public Query<SymbolSearchInput, SymbolSearchOutput> searchSymbols() {
        return new MarketQuery<>(
                this,
                "searchSymbols",
                input ->
                        input != null
                                && !input.keywords.isEmpty()
                                && !SPACE.matcher(input.keywords).matches()
                                && size(input.keywords) <= 100,
                input -> parameters("SYMBOL_SEARCH", "keywords", input.keywords),
                false,
                new SymbolSearchOutput(Collections.emptyList()),
                (input, d) -> MarketData.search(d));
    }

    /**
     * Read the exchange rate for a currency pair.
     *
     * @return Query bound to this connection.
     */
    public Query<CurrencyPairInput, CurrencyExchangeRateOutput> getCurrencyExchangeRate() {
        return new MarketQuery<>(
                this,
                "getCurrencyExchangeRate",
                input ->
                        input != null
                                && input.fromCurrency.matches("[A-Z]{3}")
                                && input.toCurrency.matches("[A-Z]{3}"),
                input ->
                        parameters(
                                "CURRENCY_EXCHANGE_RATE",
                                "from_currency",
                                input.fromCurrency,
                                "to_currency",
                                input.toCurrency),
                true,
                new CurrencyExchangeRateOutput("", "", "", ""),
                (input, d) -> MarketData.currency(d));
    }

    /**
     * Read trading venue status by region.
     *
     * @return Query bound to this connection.
     */
    public Query<MarketStatusInput, MarketStatusOutput> getMarketStatus() {
        return new MarketQuery<>(
                this,
                "getMarketStatus",
                input ->
                        input != null
                                && size(input.region) <= 100
                                && input.region.indexOf('\r') < 0
                                && input.region.indexOf('\n') < 0,
                input -> parameters("MARKET_STATUS"),
                false,
                new MarketStatusOutput(Collections.emptyList()),
                (input, d) -> MarketData.status(d, input.region));
    }

    /**
     * Read the leading US market movers.
     *
     * @return Query bound to this connection.
     */
    public Query<MarketMoversInput, MarketMoversOutput> getTopGainersLosers() {
        return new MarketQuery<>(
                this,
                "getTopGainersLosers",
                input -> input != null && input.limit >= 0 && input.limit <= 20,
                input -> parameters("TOP_GAINERS_LOSERS"),
                false,
                new MarketMoversOutput(
                        "",
                        Collections.emptyList(),
                        Collections.emptyList(),
                        Collections.emptyList()),
                (input, d) -> MarketData.movers(d, input.limit));
    }

    private static final java.util.regex.Pattern SPACE =
            java.util.regex.Pattern.compile("(?U)\\s+");

    private static boolean validSymbol(String s) {
        return s.matches("[A-Za-z0-9][A-Za-z0-9._-]{0,24}");
    }

    private static int size(String s) {
        return s.getBytes(java.nio.charset.StandardCharsets.UTF_8).length;
    }

    private static Map<String, List<String>> parameters(String function, String... pairs) {
        Map<String, List<String>> params = new TreeMap<>();
        params.put("function", Collections.singletonList(function));
        for (int n = 0; n < pairs.length; n += 2)
            params.put(pairs[n], Collections.singletonList(pairs[n + 1]));
        return params;
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid AlphaVantage operation definition", error);
        }
    }

    AlphaVantageResponse readMarket(Call call, Map<String, List<String>> params)
            throws InterruptedException {
        SecretString key;
        try {
            key = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            key = null;
        }
        if (key == null || !ProviderHttp.isHeaderSafeCredential(key.reveal()))
            return AlphaVantageResponse.failed(0, FailureKind.AUTHENTICATION, Duration.ZERO);
        params.put("apikey", Collections.singletonList(key.reveal()));
        ProviderHttpRequest request =
                ProviderHttpRequest.newBuilder(
                                "GET", baseUrl + "/query?" + ProviderHttp.encodeQueryValues(params))
                        .header("Accept", "application/json")
                        .build();
        try (ProviderHttpResponse response = transport.send(request)) {
            int status = response.getStatusCode();
            if (status == 429 || status == 408 || status >= 500) {
                return AlphaVantageResponse.failed(
                        status,
                        status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now()));
            }
            try {
                return new AlphaVantageResponse(
                        status, response.readBoundedBody(byteLimit), null, Duration.ZERO);
            } catch (BodyTooLargeException tooLarge) {
                return AlphaVantageResponse.failed(
                        status, FailureKind.RESPONSE_TOO_LARGE, Duration.ZERO);
            } catch (IOException interrupted) {
                return AlphaVantageResponse.failed(status, FailureKind.AVAILABILITY, Duration.ZERO);
            }
        } catch (IOException failure) {
            return AlphaVantageResponse.failed(0, FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                AlphaVantageClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/alphavantage/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid AlphaVantage resource", e);
        }
    }
}
