// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.MissingNode;

import io.superdurable.dexconnectors.sdk.Query;

import java.io.UnsupportedEncodingException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class FacebookLeadAdsQueries {
    private static final String LEAD_FIELDS = "id%2Ccreated_time%2Cform_id%2Cad_id";

    private FacebookLeadAdsQueries() {}

    static Query<GetLeadInput, LeadMetadata> getLead(FacebookLeadAdsClient client) {
        return new GraphQuery<>(
                client,
                "getLead",
                "found",
                new LeadMetadata("", "", "", ""),
                input ->
                        validID(input.leadId)
                                ? "/" + input.leadId + "?fields=" + LEAD_FIELDS
                                : null,
                (root, input) -> lead(root));
    }

    static Query<ListLeadFormsInput, LeadFormsPage> listLeadForms(FacebookLeadAdsClient client) {
        return new GraphQuery<>(
                client,
                "listLeadForms",
                "listed",
                new LeadFormsPage(Collections.emptyList(), ""),
                input -> pagePath(input.pageId, input.after, "leadgen_forms", "id%2Cname%2Cstatus"),
                (root, input) -> forms(root));
    }

    static Query<ListLeadsInput, LeadsPage> listLeads(FacebookLeadAdsClient client) {
        return new GraphQuery<>(
                client,
                "listLeads",
                "listed",
                new LeadsPage(Collections.emptyList(), ""),
                input -> pagePath(input.formId, input.after, "leads", LEAD_FIELDS),
                (root, input) -> leads(root, input.formId));
    }

    private static String pagePath(String id, String after, String edge, String fields) {
        if (!validID(id)
                || byteLength(after) > 4096
                || after.indexOf(0) >= 0
                || after.contains("\n")
                || after.contains("\r")) return null;
        String query = "fields=" + fields + "&limit=100";
        try {
            if (!after.isEmpty())
                query =
                        "after="
                                + URLEncoder.encode(after, "UTF-8")
                                        .replace("*", "%2A")
                                        .replace("%7E", "~")
                                + "&"
                                + query;
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
        return "/" + id + "/" + edge + "?" + query;
    }

    private static JsonNode rows(JsonNode root) {
        JsonNode data = field(root, "data");
        if (!data.isArray() || data.size() > 100) throw new IllegalArgumentException();
        return data;
    }

    private static String cursor(JsonNode root) {
        String after = text(optionalObject(optionalObject(root, "paging"), "cursors"), "after");
        if (byteLength(after) > 4096) throw new IllegalArgumentException();
        return after;
    }

    private static LeadMetadata lead(JsonNode row) {
        String id = text(row, "id"),
                formId = text(row, "form_id"),
                adId = text(row, "ad_id"),
                created = text(row, "created_time");
        if (!validID(id)
                || !validID(formId)
                || created.isEmpty()
                || (!adId.isEmpty() && !validID(adId))) throw new IllegalArgumentException();
        return new LeadMetadata(id, formId, adId, created);
    }

    private static LeadsPage leads(JsonNode root, String formId) {
        List<LeadMetadata> result = new ArrayList<>();
        for (JsonNode row : rows(root)) {
            LeadMetadata lead = lead(row);
            if (!formId.equals(lead.formId)) throw new IllegalArgumentException();
            result.add(lead);
        }
        return new LeadsPage(result, cursor(root));
    }

    private static LeadFormsPage forms(JsonNode root) {
        List<LeadFormMetadata> result = new ArrayList<>();
        for (JsonNode row : rows(root)) {
            String id = text(row, "id"), name = text(row, "name");
            if (!validID(id) || name.isEmpty()) throw new IllegalArgumentException();
            result.add(new LeadFormMetadata(id, name, text(row, "status")));
        }
        return new LeadFormsPage(result, cursor(root));
    }

    private static JsonNode optionalObject(JsonNode parent, String name) {
        JsonNode value = field(parent, name);
        if (value.isMissingNode() || value.isNull())
            return FacebookLeadAdsClient.JSON.createObjectNode();
        if (!value.isObject()) throw new IllegalArgumentException();
        return value;
    }

    static JsonNode field(JsonNode object, String name) {
        if (object == null || !object.isObject()) throw new IllegalArgumentException();
        JsonNode result = MissingNode.getInstance();
        Iterator<Map.Entry<String, JsonNode>> entries = object.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> item = entries.next();
            if (item.getKey().toLowerCase(Locale.ROOT).replace('ſ', 's').equals(name))
                result = item.getValue();
        }
        return result;
    }

    private static String text(JsonNode object, String name) {
        JsonNode value = field(object, name);
        if (value.isNull() || value.isMissingNode()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException();
        return value.textValue();
    }

    private static boolean validID(String id) {
        return id != null && id.matches("[0-9]{1,40}");
    }

    private static int byteLength(String value) {
        return value.getBytes(StandardCharsets.UTF_8).length;
    }
}
