// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import java.time.Duration;
import java.util.Iterator;

/** Validated settings shared by the GitHub operations on one project connection. */
public final class GitHubConfig {
    private static final String API_URL = "https://api.github.com";

    final String baseUrl;
    final String apiVersion;
    final Duration timeout;
    final long maxResponseBytes;
    final int defaultRepositoryLimit;
    final int maxRepositories;
    final long maxPullRequestBodyCharacters;
    final long maxPatchCharacters;
    final long maxCommitMessageCharacters;

    /** Use the manifest defaults for GitHub.com. */
    public GitHubConfig() {
        this(GitHubClient.JSON.createObjectNode());
    }

    /** Validate field names and values from saved GitHub project configuration. */
    public GitHubConfig(ObjectNode document) {
        Iterator<String> fields = document.fieldNames();
        while (fields.hasNext()) {
            switch (fields.next()) {
                case "baseUrl": case "apiVersion": case "timeout": case "maxResponseBytes":
                case "defaultRepositoryLimit": case "maxRepositories": case "maxPullRequestBodyCharacters":
                case "maxPatchCharacters": case "maxCommitMessageCharacters":
                    break;
                default: throw new IllegalArgumentException("Unexpected GitHub configuration field");
            }
        }
        baseUrl = ProviderHttp.validateBaseUrl(text(document, "baseUrl", API_URL));
        apiVersion = text(document, "apiVersion", "2026-03-10");
        if (!apiVersion.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}"))
            throw new IllegalArgumentException("GitHub API version must use YYYY-MM-DD");
        timeout = Duration.ofNanos(number(document, "timeout", Duration.ofSeconds(15).toNanos()));
        maxResponseBytes = number(document, "maxResponseBytes", 2 << 20);
        long defaultLimit = number(document, "defaultRepositoryLimit", 100);
        long hardLimit = number(document, "maxRepositories", 500);
        if (hardLimit > 500 || defaultLimit > hardLimit)
            throw new IllegalArgumentException("Invalid GitHub repository limits");
        defaultRepositoryLimit = (int) defaultLimit;
        maxRepositories = (int) hardLimit;
        maxPullRequestBodyCharacters = number(document, "maxPullRequestBodyCharacters", 4000);
        maxPatchCharacters = number(document, "maxPatchCharacters", 4000);
        maxCommitMessageCharacters = number(document, "maxCommitMessageCharacters", 4000);
    }

    private static String text(ObjectNode source, String name, String fallback) {
        JsonNode field = source.path(name);
        if (field.isMissingNode() || field.isNull() || field.isTextual() && field.textValue().isEmpty())
            return fallback;
        if (!field.isTextual()) throw new IllegalArgumentException("Invalid GitHub configuration text: " + name);
        return field.textValue();
    }

    private static long number(ObjectNode source, String name, long fallback) {
        JsonNode field = source.path(name);
        if (field.isMissingNode() || field.isNull() || field.isTextual() && field.textValue().isEmpty())
            return fallback;
        if (!field.isIntegralNumber() || !field.canConvertToLong() || field.longValue() < 0)
            throw new IllegalArgumentException("Invalid GitHub configuration number: " + name);
        return field.longValue() == 0 ? fallback : field.longValue();
    }
}
