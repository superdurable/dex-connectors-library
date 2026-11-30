// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onenet;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for OneNet. */
public final class DeviceSteps {
  private DeviceSteps() {}

  /** Concrete Dex Step input for a QueryDeviceDetail result. */
  public static final class QueryDeviceDetailResult extends QueryResult<DeviceDetail> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public QueryDeviceDetailResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") DeviceDetail value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the QueryDeviceDetail query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, QueryDeviceDetailInput, DeviceDetail, QueryDeviceDetailResult>
          newQueryDeviceDetailStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<QueryDeviceDetailInput, DeviceDetail> operation,
              ConnectionRef connection,
              Function<I, QueryDeviceDetailInput> mapInput) {
    if (!"onenet".equals(connection.getProvider())) {
      throw new IllegalArgumentException("OneNet connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        QueryDeviceDetailResult::new);
  }
}
