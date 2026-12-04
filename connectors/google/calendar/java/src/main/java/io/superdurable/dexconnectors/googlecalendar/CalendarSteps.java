// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Step factories for a named Google Calendar connection. */
public final class CalendarSteps {
  private CalendarSteps() {}

  /** Typed ListEvents result with selected branch, receipt and failure. */
  public static final class ListEventsResult extends QueryResult<ListEventsOutput> {
    /** Restore a persisted ListEvents result. */
    @JsonCreator
    public ListEventsResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ListEventsOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure the ListEvents Step with the bound operation, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, ListEventsInput, ListEventsOutput, ListEventsResult> newListEventsStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<ListEventsInput, ListEventsOutput> operation, ConnectionRef connection, Function<I, ListEventsInput> mapInput) {
    requireProvider(connection);
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, ListEventsResult::new);
  }

  /** Typed GetEvent result with selected branch, receipt and failure. */
  public static final class GetEventResult extends QueryResult<Event> {
    /** Restore a persisted GetEvent result. */
    @JsonCreator
    public GetEventResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") Event value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure the GetEvent Step with the bound operation, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, GetEventInput, Event, GetEventResult> newGetEventStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<GetEventInput, Event> operation, ConnectionRef connection, Function<I, GetEventInput> mapInput) {
    requireProvider(connection);
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, GetEventResult::new);
  }

  /** Typed QueryFreeBusy result with selected branch, receipt and failure. */
  public static final class QueryFreeBusyResult extends QueryResult<QueryFreeBusyOutput> {
    /** Restore a persisted QueryFreeBusy result. */
    @JsonCreator
    public QueryFreeBusyResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") QueryFreeBusyOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure the QueryFreeBusy Step with the bound operation, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, QueryFreeBusyInput, QueryFreeBusyOutput, QueryFreeBusyResult> newQueryFreeBusyStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<QueryFreeBusyInput, QueryFreeBusyOutput> operation, ConnectionRef connection, Function<I, QueryFreeBusyInput> mapInput) {
    requireProvider(connection);
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, QueryFreeBusyResult::new);
  }

  /** Typed CreateEvent result with selected branch, receipt and failure. */
  public static final class CreateEventResult extends MutationResult<CreateEventOutput> {
    /** Restore a persisted CreateEvent result. */
    @JsonCreator
    public CreateEventResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") CreateEventOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure the CreateEvent Step with the bound operation, input mapping and branch targets. */
  public static <I> MutationStep.ConfigBuilder<I, CreateEventInput, CreateEventOutput, CreateEventResult> newCreateEventStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Mutation<CreateEventInput, CreateEventOutput> operation, ConnectionRef connection, Function<I, CreateEventInput> mapInput) {
    requireProvider(connection);
    return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, CreateEventResult::new);
  }

  /** Typed UpdateEvent result with selected branch, receipt and failure. */
  public static final class UpdateEventResult extends MutationResult<UpdateEventOutput> {
    /** Restore a persisted UpdateEvent result. */
    @JsonCreator
    public UpdateEventResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") UpdateEventOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure the UpdateEvent Step with the bound operation, input mapping and branch targets. */
  public static <I> MutationStep.ConfigBuilder<I, UpdateEventInput, UpdateEventOutput, UpdateEventResult> newUpdateEventStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Mutation<UpdateEventInput, UpdateEventOutput> operation, ConnectionRef connection, Function<I, UpdateEventInput> mapInput) {
    requireProvider(connection);
    return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, UpdateEventResult::new);
  }

  private static void requireProvider(ConnectionRef connection) {
    if (!CalendarClient.PROVIDER.equals(connection.getProvider()))
      throw new IllegalArgumentException("Google Calendar requires a Google connection");
  }
}
