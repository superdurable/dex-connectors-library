// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/** Create one row. Choose exactly one of dataSourceId or databaseId. */
public final class CreatePageInput {
    /** Notion data source ID from Manage data sources. */
    public final String dataSourceId;
    /** A database ID or link when the database contains exactly one data source. */
    public final String databaseId;
    /** Up to 100 initial property values. Omitted properties keep their defaults. */
    public final Map<String, PropertyValue> properties;
    /** Optional plain-text body, with up to 50,000 characters and 100 paragraphs. */
    public final String bodyText;

    /** Supply the destination, absolute initial properties and optional body. */
    @JsonCreator
    public CreatePageInput(@JsonProperty("dataSourceId") String dataSourceId, @JsonProperty("databaseId") String databaseId,
            @JsonProperty("properties") Map<String, PropertyValue> properties, @JsonProperty("bodyText") String bodyText) {
        this.dataSourceId = NotionRecords.empty(dataSourceId);
        this.databaseId = NotionRecords.empty(databaseId);
        this.properties = properties == null ? Collections.emptyMap()
                : Collections.unmodifiableMap(new LinkedHashMap<>(properties));
        this.bodyText = NotionRecords.empty(bodyText);
    }
}
