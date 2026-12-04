// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lianlianpay;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for LianLianPay. */
public final class PaymentSteps {
  private PaymentSteps() {}

  /** Concrete Dex Step input for a QueryPaymentStatus result. */
  public static final class QueryPaymentStatusResult extends QueryResult<PaymentStatusResult> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public QueryPaymentStatusResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") PaymentStatusResult value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the QueryPaymentStatus query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<
              I, QueryPaymentStatusInput, PaymentStatusResult, QueryPaymentStatusResult>
          newQueryPaymentStatusStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<QueryPaymentStatusInput, PaymentStatusResult> operation,
              ConnectionRef connection,
              Function<I, QueryPaymentStatusInput> mapInput) {
    if (!"lianlianpay".equals(connection.getProvider())) {
      throw new IllegalArgumentException("LianLianPay connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        QueryPaymentStatusResult::new);
  }
}
