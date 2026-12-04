// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sfexpress;

import com.fasterxml.jackson.annotation.*;
import java.util.List;

/** Standard route history for one application-owned waybill. */
public final class RouteQueryResult {
  /** Waybill number returned by the provider. */
  public final String waybillNumber;

  /** At most 100 events, in provider order. */
  public final List<RouteEvent> routes;

  /** Construct a route history. */
  @JsonCreator
  public RouteQueryResult(
      @JsonProperty("waybillNumber") String waybillNumber,
      @JsonProperty("routes") List<RouteEvent> routes) {
    this.waybillNumber = waybillNumber;
    this.routes = routes;
  }
}
