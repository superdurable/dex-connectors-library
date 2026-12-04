// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidi100;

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
        parameters.put("com", input.carrierCode);
        parameters.put("num", input.trackingNumber);
        if (!input.phone.isEmpty()) parameters.put("phone", input.phone);
        parameters.put("show", "0");
        parameters.put("order", "desc");
        String content = Kuaidi100Client.JSON.writeValueAsString(parameters);
        Map<String, String> fields = new TreeMap<>();
        fields.put("customer", account.customer.reveal());
        fields.put("param", content);
        fields.put(
                "sign",
                hexDigest(content + account.key.reveal() + account.customer.reveal())
                        .toUpperCase(Locale.ROOT));
        return ProviderHttpRequest.newBuilder("POST", endpoint + "/poll/query.do")
                .header("Content-Type", "application/x-www-form-urlencoded")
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
