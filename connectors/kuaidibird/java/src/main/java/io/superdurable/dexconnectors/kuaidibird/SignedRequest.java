// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidibird;

import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.*;
import java.util.*;

final class SignedRequest {
    static ProviderHttpRequest build(String endpoint, Credentials account, QueryTrackingInput input)
            throws IOException {
        Map<String, String> parameters = new LinkedHashMap<>();
        parameters.put("ShipperCode", input.carrierCode);
        parameters.put("LogisticCode", input.trackingNumber);
        String content = KuaidiBirdClient.JSON.writeValueAsString(parameters);
        Map<String, String> fields = new TreeMap<>();
        fields.put("RequestData", content);
        fields.put("EBusinessID", account.businessId.reveal());
        fields.put("RequestType", "1002");
        fields.put("DataType", "2");
        fields.put(
                "DataSign",
                Base64.getEncoder()
                        .encodeToString(
                                hexDigest(content + account.apiKey.reveal())
                                        .getBytes(StandardCharsets.US_ASCII)));
        return ProviderHttpRequest.newBuilder(
                        "POST", endpoint + "/Ebusiness/EbusinessOrderHandle.aspx")
                .header("Content-Type", "application/x-www-form-urlencoded;charset=utf-8")
                .header("Accept", "application/json")
                .body(form(fields).getBytes(StandardCharsets.UTF_8))
                .build();
    }

    private static String hexDigest(String value) {
        try {
            byte[] digest =
                    MessageDigest.getInstance("MD5").digest(value.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder();
            for (byte b : digest) hex.append(String.format(Locale.ROOT, "%02x", b));
            return hex.toString();
        } catch (NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException("MD5 signing unavailable", unavailable);
        }
    }

    private static String form(Map<String, String> fields) throws IOException {
        StringJoiner encoded = new StringJoiner("&");
        for (Map.Entry<String, String> entry : fields.entrySet())
            encoded.add(
                    URLEncoder.encode(entry.getKey(), "UTF-8")
                            + "="
                            + URLEncoder.encode(entry.getValue(), "UTF-8"));
        return encoded.toString();
    }
}
