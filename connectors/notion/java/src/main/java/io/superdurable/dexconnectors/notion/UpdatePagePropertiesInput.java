// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/** Replace listed property values on one Notion page. */
public final class UpdatePagePropertiesInput {
    /** Compact or dashed page ID, or a Notion page link. */
    public final String pageId;
    /** One to 100 properties to replace. Omitted properties keep their values. */
    public final Map<String, PropertyValue> properties;

    /** Supply the page and the absolute values to apply. */
    @JsonCreator
    public UpdatePagePropertiesInput(@JsonProperty("pageId") String pageId,
            @JsonProperty("properties") Map<String, PropertyValue> properties) {
        this.pageId = pageId;
        this.properties = properties == null ? Collections.emptyMap() : Collections.unmodifiableMap(new LinkedHashMap<>(properties));
    }
}
