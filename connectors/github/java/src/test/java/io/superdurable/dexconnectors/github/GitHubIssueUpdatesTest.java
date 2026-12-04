// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertEquals;

final class GitHubIssueUpdatesTest {
    @Test
    void derivesIssueUrlsOnlyFromKnownApiBases() {
        String path = "/octocat/hello-world/issues/42";
        assertEquals("https://github.com" + path, GitHubIssueUpdates.issueWebUrl("https://api.github.com", path));
        assertEquals("https://git.example.com:9443" + path,
                GitHubIssueUpdates.issueWebUrl("https://git.example.com:9443/api/v3/", path));
        assertEquals("", GitHubIssueUpdates.issueWebUrl("http://127.0.0.1:12345", path));
    }
}
