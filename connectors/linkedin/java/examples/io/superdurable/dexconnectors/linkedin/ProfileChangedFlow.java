// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.trigger.*;
import java.nio.file.Path;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;

/** Start a Flow for each change delivered by the connected LinkedIn member. */
public final class ProfileChangedFlow implements Flow<ProfileChangedEvent> {
  private final RecordProfileChange record = new RecordProfileChange();

  @Override
  public String getFlowType() {
    return "JavaLinkedInProfileChange";
  }

  @Override
  public StepList<ProfileChangedEvent> getSteps() {
    return StepList.startStep(record);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  /** Bind the connected member's profile changes to this Flow. */
  public static TriggerBindingDefinition profileChangedBinding() {
    return GeneratedTriggerBindings.defineProfileChangedTriggerBinding(
        "linkedin-profile-watcher", "own-profile-changes", null);
  }

  // dex:group group-id:change group-label:"Profile change"
  // dex:explanation text:"Return the profile change from the connected LinkedIn member."
  public static final class RecordProfileChange implements Step<ProfileChangedEvent> {
    @Override
    public Class<ProfileChangedEvent> getInputType() {
      return ProfileChangedEvent.class;
    }

    @Override
    public StepDecision execute(Context context, ProfileChangedEvent event) {
      return StepDecision.gracefulComplete(event);
    }
  }

  static void serve(LoadedProject project, TriggerContext context, Path cachePath)
      throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    ProfileChangedFlow flow = new ProfileChangedFlow();
    Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
    try (BlobCache cache = BlobCache.open(new BlobCacheConfig(cachePath.toString(), 16L << 20));
        Client client = new Client(registry, cache, new ClientOptions(address));
        Worker worker =
            new Worker(
                registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      TriggerBindingDefinition binding = profileChangedBinding();
      TriggerTarget<ProfileChangedEvent> target =
          DexTriggerTargets.newDexFlowTriggerTarget(
              client,
              flow,
              event -> true,
              event -> "linkedin-profile-change-" + event.getId(),
              TriggerEvent::getPayload,
              null);
      TriggerRunner trigger =
          ProjectProfileChanges.newProjectProfileChangedTrigger(
              project, binding.getConnectionName(), binding.getBindingName(), target);
      FutureTask<Void> serving =
          new FutureTask<>(
              () -> {
                try {
                  worker.start();
                  return null;
                } finally {
                  context.getCancellation().cancel();
                }
              });
      new Thread(serving, "linkedin-profile-change-worker").start();
      try {
        worker.waitPullRegistered(Duration.ofSeconds(15));
        trigger.run(context);
      } catch (TriggerDeliveryAbortedException cancelled) {
        if (!context.getCancellation().isCancelled()) throw cancelled;
      } finally {
        worker.stop();
        serving.get();
      }
    }
  }
}
