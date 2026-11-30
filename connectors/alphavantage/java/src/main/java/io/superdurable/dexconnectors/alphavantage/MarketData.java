// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.core.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class MarketData {
    // Go overlays repeated object and array members in provider order.
    private static final class Members extends ArrayList<Map.Entry<String, Object>> {}

    private static final Object NON_STRING = new Object();
    private final Members fields;

    private MarketData(Members fields) {
        this.fields = fields;
    }

    static MarketData parse(byte[] bytes) throws IOException {
        try (JsonParser parser =
                AlphaVantageClient.JSON
                        .getFactory()
                        .createParser(new String(bytes, StandardCharsets.UTF_8))) {
            if (parser.nextToken() == null) throw new IOException("empty document");
            Object root = read(parser);
            if (parser.nextToken() != null) throw new IOException("trailing data");
            return new MarketData(object(root));
        }
    }

    private static Object read(JsonParser parser) throws IOException {
        switch (parser.currentToken()) {
            case START_OBJECT:
                Members fields = new Members();
                while (parser.nextToken() != JsonToken.END_OBJECT) {
                    if (parser.currentToken() != JsonToken.FIELD_NAME)
                        throw new IOException("invalid object");
                    String key = parser.currentName();
                    parser.nextToken();
                    fields.add(new AbstractMap.SimpleImmutableEntry<>(key, read(parser)));
                }
                return fields;
            case START_ARRAY:
                List<Object> array = new ArrayList<>();
                while (parser.nextToken() != JsonToken.END_ARRAY) array.add(read(parser));
                return array;
            case VALUE_STRING:
                return parser.getText();
            case VALUE_NULL:
                return null;
            case VALUE_NUMBER_INT:
            case VALUE_NUMBER_FLOAT:
            case VALUE_FALSE:
            case VALUE_TRUE:
                return NON_STRING;
            default:
                throw new IOException("invalid value");
        }
    }

    private static Members object(Object value) {
        if (value == null) return new Members();
        if (!(value instanceof Members)) throw new IllegalArgumentException("expected object");
        return (Members) value;
    }

    private static boolean sameField(String key, String name) {
        if (key.length() != name.length()) return false;
        for (int i = 0; i < name.length(); i++) {
            char c = key.charAt(i);
            if (c == 'ſ') c = 's';
            if (c == 'K') c = 'k';
            if (c > 127 || Character.toLowerCase(c) != Character.toLowerCase(name.charAt(i)))
                return false;
        }
        return true;
    }

    private boolean has(String key) {
        for (Map.Entry<String, Object> field : fields) if (field.getKey().equals(key)) return true;
        return false;
    }

    boolean rateLimited() {
        if (has("Note")) return true;
        Object info = null;
        for (Map.Entry<String, Object> field : fields)
            if (field.getKey().equals("Information")) info = field.getValue();
        if (!(info instanceof String)) return false;
        String text = ((String) info).toLowerCase(Locale.ROOT);
        return text.contains("rate limit")
                || text.contains("call frequency")
                || text.contains("requests per day");
    }

    boolean providerRejected() {
        return has("Information") || has("Error Message");
    }

    private static void overlay(Object value, String[] names, String[] row) {
        for (Map.Entry<String, Object> field : object(value)) {
            for (int i = 0; i < names.length; i++) {
                if (!sameField(field.getKey(), names[i]) || field.getValue() == null) continue;
                if (!(field.getValue() instanceof String))
                    throw new IllegalArgumentException("expected string");
                row[i] = (String) field.getValue();
            }
        }
    }

    private static boolean absent(String s) {
        return s == null || s.isEmpty();
    }

    private static void complete(String[] fields) {
        for (String s : fields) if (absent(s)) throw new IllegalArgumentException("missing field");
    }

    private String[] nested(String name, String... keys) {
        String[] result = new String[keys.length];
        for (Map.Entry<String, Object> f : fields)
            if (sameField(f.getKey(), name)) overlay(f.getValue(), keys, result);
        return result;
    }

    private List<String[]> rows(String name, String... keys) {
        List<String[]> backing = new ArrayList<>();
        int length = -1;
        for (Map.Entry<String, Object> f : fields) {
            if (!sameField(f.getKey(), name)) continue;
            if (f.getValue() == null) {
                backing.clear();
                length = -1;
                continue;
            }
            if (!(f.getValue() instanceof List) || f.getValue() instanceof Members)
                throw new IllegalArgumentException("expected array");
            List<?> array = (List<?>) f.getValue();
            length = array.size();
            if (length == 0) backing.clear();
            for (int i = 0; i < length; i++) {
                if (i == backing.size()) backing.add(new String[keys.length]);
                overlay(array.get(i), keys, backing.get(i));
            }
        }
        if (length < 0) throw new IllegalArgumentException("missing list");
        List<String[]> rows = backing.subList(0, length);
        for (String[] row : rows) complete(row);
        return rows;
    }

    static GlobalQuoteOutput quote(MarketData d) {
        String[] f = d.nested("Global Quote", "01. symbol", "05. price", "07. latest trading day");
        if (absent(f[0]) && absent(f[1]) && absent(f[2])) return null;
        complete(f);
        return new GlobalQuoteOutput(f[0], f[1], f[2]);
    }

    // Go orders date keys by UTF-8 even when a provider supplies non-ASCII text.
    private static int newestFirst(String left, String right) {
        PrimitiveIterator.OfInt a = left.codePoints().iterator();
        PrimitiveIterator.OfInt b = right.codePoints().iterator();
        while (a.hasNext() && b.hasNext()) {
            int difference = Integer.compare(b.nextInt(), a.nextInt());
            if (difference != 0) return difference;
        }
        return Boolean.compare(b.hasNext(), a.hasNext());
    }

    static DailySeriesOutput daily(MarketData d, String symbol) {
        Map<String, String[]> series = new TreeMap<>(MarketData::newestFirst);
        String[] keys = {"1. open", "2. high", "3. low", "4. close", "5. volume"};
        for (Map.Entry<String, Object> f : d.fields) {
            if (!sameField(f.getKey(), "Time Series (Daily)")) continue;
            if (f.getValue() == null) {
                series.clear();
                continue;
            }
            for (Map.Entry<String, Object> day : object(f.getValue())) {
                String[] row = new String[5];
                overlay(day.getValue(), keys, row);
                series.put(day.getKey(), row);
            }
        }
        if (series.isEmpty()) return null;
        List<DailyPrice> days = new ArrayList<>();
        series.forEach(
                (date, row) -> {
                    complete(row);
                    days.add(new DailyPrice(date, row[0], row[1], row[2], row[3], row[4]));
                });
        return new DailySeriesOutput(symbol, days);
    }

    static SymbolSearchOutput search(MarketData d) {
        List<SymbolMatch> matches = new ArrayList<>();
        for (String[] row : d.rows("bestMatches", "1. symbol", "2. name", "4. region"))
            matches.add(new SymbolMatch(row[0], row[1], row[2]));
        return new SymbolSearchOutput(matches);
    }

    static CurrencyExchangeRateOutput currency(MarketData d) {
        String[] f =
                d.nested(
                        "Realtime Currency Exchange Rate",
                        "1. From_Currency Code",
                        "3. To_Currency Code",
                        "5. Exchange Rate",
                        "6. Last Refreshed");
        if (absent(f[0]) && absent(f[1]) && absent(f[2])) return null;
        complete(f);
        return new CurrencyExchangeRateOutput(f[0], f[1], f[2], f[3]);
    }

    static MarketStatusOutput status(MarketData d, String region) {
        List<TradingMarket> markets = new ArrayList<>();
        for (String[] row :
                d.rows("markets", "market_type", "region", "primary_exchanges", "current_status")) {
            if (region.isEmpty() || region.equals(row[1]))
                markets.add(new TradingMarket(row[0], row[1], row[2], row[3]));
        }
        return new MarketStatusOutput(markets);
    }

    static MarketMoversOutput movers(MarketData d, long limit) {
        String[] stamp = new String[1];
        overlay(d.fields, new String[] {"last_updated"}, stamp);
        complete(stamp);
        return new MarketMoversOutput(
                stamp[0],
                d.moversList("top_gainers", limit),
                d.moversList("top_losers", limit),
                d.moversList("most_actively_traded", limit));
    }

    private List<MarketMover> moversList(String key, long limit) {
        List<MarketMover> movers = new ArrayList<>();
        for (String[] f : rows(key, "ticker", "price")) {
            if (limit != 0 && movers.size() >= limit) break;
            movers.add(new MarketMover(f[0], f[1]));
        }
        return movers;
    }
}
