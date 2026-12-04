// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.regex.Pattern;

final class GraphQueries {
    private static final String AD_FIELDS = "id,name,status,effective_status";
    private static final String INSIGHT_FIELDS =
            "account_id,campaign_id,adset_id,ad_id,date_start,date_stop,impressions,clicks,spend";
    private static final Pattern NUMERIC_ID = Pattern.compile("[0-9]{1,40}");
    private static final Pattern OBJECT_ID = Pattern.compile("(?:act_)?[0-9]{1,40}");
    private static final Pattern DATE_PRESET = Pattern.compile("[a-z0-9_]{1,40}");
    private static final Pattern CURSOR = Pattern.compile("[A-Za-z0-9_+=/-]{1,1000}");
    private static final Pattern DATE = Pattern.compile("[0-9]{4}-[0-9]{2}-[0-9]{2}");
    private static final Pattern COUNT = Pattern.compile("[0-9]+");
    private static final Pattern AMOUNT = Pattern.compile("[0-9]+(?:\\.[0-9]+)?");

    private GraphQueries() {}

    static Query<GetAdInput, AdMetadata> getAd(MetaAdsInsightsClient client) {
        return new GraphQuery<>(client, "getAd", "found", new AdMetadata("", "", "", ""),
                GraphQueries::adPath, (input, document) -> ad(document, input.adId));
    }

    static Query<ListMarketingObjectsInput, MarketingObjectsPage> listCollection(
            MetaAdsInsightsClient client, String operation, String collection) {
        return new GraphQuery<>(client, operation, "listed",
                new MarketingObjectsPage(Collections.emptyList(), ""),
                input -> collectionPath(collection, input), (input, document) -> collectionPage(document));
    }

    static Query<GetInsightsInput, InsightsPage> getInsights(MetaAdsInsightsClient client) {
        return new GraphQuery<>(client, "getInsights", "listed", new InsightsPage(Collections.emptyList(), ""),
                GraphQueries::insightsPath, (input, document) -> insightsPage(document));
    }

    private static String adPath(GetAdInput input) {
        if (!NUMERIC_ID.matcher(input.adId).matches()) throw new IllegalArgumentException("Meta ad ID is invalid");
        return "/" + input.adId + "?" + ProviderHttp.encodeQueryValues(pageQuery(AD_FIELDS, 0, ""));
    }

    private static String collectionPath(String collection, ListMarketingObjectsInput input) {
        if (!NUMERIC_ID.matcher(input.accountId).matches())
            throw new IllegalArgumentException("Meta ad account ID is invalid");
        return "/act_" + input.accountId + "/" + collection + "?"
                + ProviderHttp.encodeQueryValues(pageQuery(AD_FIELDS, input.limit, input.after));
    }

    private static String insightsPath(GetInsightsInput input) {
        if (!OBJECT_ID.matcher(input.objectId).matches()
                || !input.datePreset.isEmpty() && !DATE_PRESET.matcher(input.datePreset).matches())
            throw new IllegalArgumentException("Meta ad object ID or date preset is invalid");
        Map<String, List<String>> query = pageQuery(INSIGHT_FIELDS, input.limit, input.after);
        if (!input.datePreset.isEmpty()) query.put("date_preset", Collections.singletonList(input.datePreset));
        return "/" + input.objectId + "/insights?" + ProviderHttp.encodeQueryValues(query);
    }

    private static Map<String, List<String>> pageQuery(String fields, long limit, String after) {
        if (limit < 0 || limit > 500 || !after.isEmpty() && !CURSOR.matcher(after).matches())
            throw new IllegalArgumentException("Meta page limit or cursor is invalid");
        Map<String, List<String>> values = new TreeMap<>();
        values.put("fields", Collections.singletonList(fields));
        if (limit != 0) values.put("limit", Collections.singletonList(Long.toString(limit)));
        if (!after.isEmpty()) values.put("after", Collections.singletonList(after));
        return values;
    }

    private static MarketingObjectsPage collectionPage(JsonNode document) {
        List<AdMetadata> objects = new ArrayList<>();
        for (JsonNode row : rows(document)) {
            String id = text(row, "id");
            if (!NUMERIC_ID.matcher(id).matches()) throw invalidDocument();
            objects.add(ad(row, id));
        }
        return new MarketingObjectsPage(objects, nextCursor(document));
    }

    private static InsightsPage insightsPage(JsonNode document) {
        List<InsightMetrics> metrics = new ArrayList<>();
        for (JsonNode row : rows(document)) metrics.add(insights(row));
        return new InsightsPage(metrics, nextCursor(document));
    }

    private static AdMetadata ad(JsonNode row, String id) {
        String name = text(row, "name");
        String status = text(row, "status");
        String effectiveStatus = text(row, "effective_status");
        if (!id.equals(text(row, "id")) || name.isEmpty() || status.isEmpty() || effectiveStatus.isEmpty())
            throw invalidDocument();
        return new AdMetadata(id, name, status, effectiveStatus);
    }

    private static InsightMetrics insights(JsonNode row) {
        String account = text(row, "account_id");
        String start = text(row, "date_start");
        String stop = text(row, "date_stop");
        String impressions = text(row, "impressions");
        String clicks = text(row, "clicks");
        String spend = text(row, "spend");
        if (account.isEmpty() || !DATE.matcher(start).matches() || !DATE.matcher(stop).matches()
                || !COUNT.matcher(impressions).matches() || !COUNT.matcher(clicks).matches()
                || !AMOUNT.matcher(spend).matches()) throw invalidDocument();
        return new InsightMetrics(account, text(row, "campaign_id"), text(row, "adset_id"),
                text(row, "ad_id"), start, stop, impressions, clicks, spend);
    }

    private static JsonNode rows(JsonNode document) {
        JsonNode rows = document.path("data");
        if (!rows.isArray()) throw invalidDocument();
        return rows;
    }

    private static String nextCursor(JsonNode document) {
        JsonNode paging = document.path("paging");
        String next = text(paging, "next");
        String after = text(paging.path("cursors"), "after");
        if (next.isEmpty()) return "";
        if (!CURSOR.matcher(after).matches()) throw invalidDocument();
        return after;
    }

    private static String text(JsonNode object, String name) {
        if (object.isMissingNode() || object.isNull()) return "";
        if (!object.isObject()) throw invalidDocument();
        JsonNode value = object.path(name);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw invalidDocument();
        return value.textValue();
    }

    private static IllegalArgumentException invalidDocument() {
        return new IllegalArgumentException("Meta returned invalid metadata");
    }
}
