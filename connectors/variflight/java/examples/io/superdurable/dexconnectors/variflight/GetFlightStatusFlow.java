// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.variflight;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.variflight.FlightStatusSteps.*;
import io.superdurable.dexconnectors.variflight.GetFlightStatusFlow.FlightStatusRequest;

/** Read flight status for a local departure date. */
public final class GetFlightStatusFlow implements Flow<FlightStatusRequest> {
  /** Form input for this VariFlight Flow. */
  public static final class FlightStatusRequest {
    /** Read flight status for a local departure date. */
    public String flightNumber;

    /** Local departure date in YYYY-MM-DD format. */
    public String departureDate;

    /** Create a request for Dex Web. */
    public FlightStatusRequest() {}

    /** Select the flight status to read. */
    public FlightStatusRequest(String flightNumber, String departureDate) {
      this.flightNumber = flightNumber;
      this.departureDate = departureDate;
    }
  }

  private final QueryStep<
          FlightStatusRequest, GetFlightStatusInput, GetFlightStatusOutput, GetFlightStatusResult>
      query;
  private final ReturnGetFlightStatusOutput complete = new ReturnGetFlightStatusOutput();

  /** Bind the VariFlight query when the Worker registers this Flow. */
  public GetFlightStatusFlow(Query<GetFlightStatusInput, GetFlightStatusOutput> operation) {
    query =
        new QueryStep<
            FlightStatusRequest,
            GetFlightStatusInput,
            GetFlightStatusOutput,
            GetFlightStatusResult>(
            FlightStatusSteps.newGetFlightStatusStep(
                    "GetFlightStatus",
                    FlightStatusRequest.class,
                    new StepAnnotations(
                        "flights",
                        "VariFlight flight status",
                        "Read flight status for a local departure date."),
                    operation,
                    new ConnectionRef("variflight", "variflight"),
                    input -> new GetFlightStatusInput(input.flightNumber, input.departureDate))
                .branch("found", ReturnGetFlightStatusOutput.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaVariFlightGetFlightStatus";
  }

  @Override
  public StepList<FlightStatusRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:flights group-label:"VariFlight flight status"
  // dex:explanation text:"Return the VariFlight result."
  public static final class ReturnGetFlightStatusOutput implements Step<GetFlightStatusResult> {
    @Override
    public Class<GetFlightStatusResult> getInputType() {
      return GetFlightStatusResult.class;
    }

    @Override
    public StepDecision execute(Context context, GetFlightStatusResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
