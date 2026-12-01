// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;
import java.io.IOException;
import java.time.*;
import java.util.*;

final class CreateDocumentOperation implements Mutation<CreateDocumentInput, CreateDocumentOutput> {
  private static final ObjectMapper JSON = new ObjectMapper();
  private static final CreateDocumentOutput EMPTY =
      new CreateDocumentOutput(new CreatedDocument("", "", null, "", null, false), false);
  private final DocsClient client;
  private final MutationDefinition definition;
  private final long textLimit;

  CreateDocumentOperation(DocsClient client, MutationDefinition definition, long textLimit) {
    this.client = client;
    this.definition = definition;
    this.textLimit = textLimit;
  }

  public MutationDefinition definition() {
    return definition;
  }

  public String idempotencyKey(CallId id, CreateDocumentInput input) {
    return id.value();
  }

  public MutationAttempt<CreateDocumentOutput> invoke(Call call, CreateDocumentInput input)
      throws InterruptedException {
    try {
      if (input == null) throw new IllegalArgumentException();
      input.validate(textLimit);
    } catch (IllegalArgumentException invalid) {
      return branch(
          "defect", FailureKind.VALIDATION, "invalid document creation input", Receipt.empty());
    }
    String key = call.getIdempotencyKey();
    if (key == null
        || key.isEmpty()
        || key.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 100)
      return branch(
          "defect", FailureKind.LOCAL_DEFECT, "invalid document creation key", Receipt.empty());
    Fence fence;
    try {
      fence =
          new Fence(
              call,
              definition.getStepDefaults().getExecuteMethodTimeout(),
              Fence.DEFAULT_WRITE_WINDOW_FRACTION,
              call.getMaxSends());
    } catch (IllegalArgumentException invalid) {
      return branch("defect", FailureKind.LOCAL_DEFECT, "invalid dispatch fence", Receipt.empty());
    }
    DispatchDecision decision = fence.decide();
    boolean first =
        decision.getKind() == DecisionKind.SEND_ALLOWED && decision.getMaximumPriorSends() == 0;
    DocsClient.DocumentSession session;
    try {
      session = client.openSession(call);
    } catch (IOException | RuntimeException unavailable) {
      return first
          ? beforeSend(fence, FailureKind.AUTHENTICATION)
          : retry(FailureKind.AUTHENTICATION, Duration.ZERO);
    }
    if (session == null) {
      if (decision.getKind() == DecisionKind.FAIL_CLOSED)
        return retry(FailureKind.AUTHENTICATION, Duration.ZERO);
      return first
          ? branch(
              "defect",
              FailureKind.AUTHENTICATION,
              "connection credentials unavailable",
              Receipt.empty())
          : unknown(true, FailureKind.AUTHENTICATION, Receipt.empty());
    }
    return new CreateAttempt(
            session,
            fence,
            decision,
            key,
            call.getMaxSends(),
            ConnectorSteps.attemptObservedAt(call.getContext())
                .plus(definition.getStepDefaults().getExecuteMethodTimeout()))
        .run(input);
  }

  private static final class CreateAttempt {
    final DocsClient.DocumentSession session;
    final Instant attemptEnd;
    final Fence fence;
    final DispatchDecision decision;
    final String key;
    final boolean atCap, hasPrior, lastSend;

    CreateAttempt(
        DocsClient.DocumentSession session,
        Fence fence,
        DispatchDecision decision,
        String key,
        int maxSends,
        Instant attemptEnd) {
      this.attemptEnd = attemptEnd;
      this.session = session;
      this.fence = fence;
      this.decision = decision;
      this.key = key;
      atCap = decision.getKind() == DecisionKind.READ_BACK_REQUIRED;
      hasPrior = decision.getMaximumPriorSends() > 0;
      lastSend = decision.getMaximumPriorSends() + 1 >= maxSends;
    }

    MutationAttempt<CreateDocumentOutput> run(CreateDocumentInput input)
        throws InterruptedException {
      if (decision.getKind() == DecisionKind.FAIL_CLOSED) {
        MutationAttempt<CreateDocumentOutput> found = confirm(true);
        return found == null ? retry(FailureKind.AVAILABILITY, Duration.ZERO) : found;
      }
      String saved = decision.getMarker() == null ? "" : decision.getMarker().getProviderId();
      boolean possible = hasPrior || !saved.isEmpty();
      if (DocsDocument.DRIVE_ID.matcher(saved).matches()
          && decision.getMarker().getCallId().equals(session.call.getId())) {
        DocsClient.Exchange response;
        try {
          response = session.readDrive(DriveCreateRequest.filePath(saved), attemptEnd);
        } catch (IOException unavailable) {
          return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
        if (response.retryable()) return retry(response.failureKind(), response.delay);
        if (response.success() && response.body != null) {
          try {
            CreatedDocument doc = DriveDocumentLookup.document(response.body);
            if (saved.equals(doc.documentId) && safe(doc)) return created(doc, true, response);
          } catch (IOException invalid) {
            /* Search the private Drive property when saved metadata is unusable. */
          }
        }
      }
      DocsClient.Exchange lookup;
      try {
        lookup = session.readDrive(DriveCreateRequest.lookupPath(key), attemptEnd);
      } catch (IOException unavailable) {
        return possible
            ? retry(FailureKind.TRANSPORT, Duration.ZERO)
            : beforeSend(fence, FailureKind.AVAILABILITY);
      }
      Receipt receipt = session.receipt(lookup, "");
      if (lookup.retryable())
        return possible
            ? retry(lookup.failureKind(), lookup.delay)
            : beforeSend(fence, FailureKind.AVAILABILITY);
      if (!lookup.success())
        return possible
            ? unknown(atCap, lookup.failureKind(), receipt)
            : branch(
                "providerRejected",
                lookup.failureKind(),
                "Drive rejected duplicate lookup",
                receipt);
      if (lookup.body == null)
        return possible
            ? unknown(atCap, FailureKind.RESPONSE_TOO_LARGE, receipt)
            : branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "duplicate lookup exceeds the response limit",
                receipt);
      try {
        DriveDocumentLookup result = DriveDocumentLookup.decode(lookup.body);
        if (result.earliest != null) {
          if (!safe(result.earliest)) throw new IOException();
          return created(result.earliest, true, lookup);
        }
        if (result.incomplete)
          return possible
              ? retry(FailureKind.AVAILABILITY, Duration.ZERO)
              : beforeSend(fence, FailureKind.AVAILABILITY);
      } catch (IOException invalid) {
        return possible
            ? unknown(atCap, FailureKind.PROTOCOL, receipt)
            : branch(
                "invalidResponse", FailureKind.PROTOCOL, "invalid Drive duplicate lookup", receipt);
      }
      if (atCap || !saved.isEmpty()) return unknown(atCap, FailureKind.TRANSPORT, receipt);
      DriveCreateRequest request;
      try {
        request = DriveCreateRequest.encode(input, key);
      } catch (IOException invalid) {
        return hasPrior
            ? unknown(true, FailureKind.LOCAL_DEFECT, receipt)
            : branch("defect", FailureKind.LOCAL_DEFECT, "invalid upload metadata", receipt);
      }
      DocsClient.Exchange response;
      try {
        response = fence.dispatch(deadline -> session.createDriveFile(request, deadline));
      } catch (CheckpointException
          | DispatchNotAllowedException
          | InsufficientAttemptTimeException unavailable) {
        return retry(FailureKind.AVAILABILITY, Duration.ZERO);
      } catch (IOException unavailable) {
        if (unavailable instanceof ProviderTransportException) {
          ProviderTransportException transport = (ProviderTransportException) unavailable;
          if (transport.isProvablyNotSent()) return canResend(FailureKind.TRANSPORT, Duration.ZERO);
          if (transport.getStatusCode() != null) {
            int status = transport.getStatusCode();
            if (status >= 200 && status < 300)
              return accepted("", FailureKind.TRANSPORT, Receipt.empty());
            if (status == 429 || status == 503) {
              Duration delay =
                  transport.getHeaders() == null
                      ? Duration.ZERO
                      : ProviderHttp.parseRetryAfter(
                          transport.getHeaders().first("Retry-After"), Instant.now());
              return throttled(
                  status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY, delay);
            }
          }
        }
        return reconcile(FailureKind.TRANSPORT, Receipt.empty());
      }
      return afterDispatch(response);
    }

    MutationAttempt<CreateDocumentOutput> afterDispatch(DocsClient.Exchange response)
        throws InterruptedException {
      Receipt receipt = session.receipt(response, "");
      if (response.success() && response.body != null) {
        try {
          CreatedDocument doc = DriveDocumentLookup.document(response.body);
          if (safe(doc)) {
            save(doc.documentId);
            return created(doc, false, response);
          }
        } catch (IOException invalid) {
          /* A successful status still proves acceptance. */
        }
      }
      String id = DriveDocumentLookup.acceptedId(response.body);
      boolean acceptedId = !id.isEmpty();
      if (session.keys.containsSecret(id) || session.initial.containsSecret(id)) id = "";
      if (response.success() || acceptedId)
        return accepted(
            id,
            response.body == null ? FailureKind.RESPONSE_TOO_LARGE : FailureKind.PROTOCOL,
            receipt);
      if (response.failureKind() == FailureKind.RATE_LIMIT || response.status == 503)
        return throttled(response.failureKind(), response.delay);
      if (response.body != null && response.status == 401) {
        try {
          if (session.refreshRejectedCredential())
            return canResend(FailureKind.AUTHENTICATION, Duration.ZERO);
        } catch (ReauthorizationRequiredException
            | io.superdurable.dexconnectors.sdk.projectconfig.CredentialBrokerRejectedException
                terminal) {
          /* A rejected grant requires reconnection. */
        } catch (IOException | RuntimeException transientFailure) {
          return canResend(FailureKind.AUTHENTICATION, Duration.ZERO);
        }
      }
      if (response.body != null
          && Arrays.asList(400, 401, 403, 404, 411, 413, 414, 415, 422).contains(response.status)) {
        if (hasPrior) return unknown(true, response.failureKind(), receipt);
        try {
          fence.recordCanResend();
        } catch (CheckpointException | DispatchNotAllowedException ignored) {
          /* The refusal is terminal. */
        }
        return branch(
            "providerRejected",
            response.failureKind(),
            "Drive rejected document creation",
            receipt);
      }
      return reconcile(response.failureKind(), receipt);
    }

    boolean safe(CreatedDocument doc) {
      return !session.containsSecret(JSON.valueToTree(doc));
    }

    MutationAttempt<CreateDocumentOutput> created(
        CreatedDocument doc, boolean earlier, DocsClient.Exchange response) {
      return MutationAttempt.branch(
          "created",
          new CreateDocumentOutput(doc, earlier),
          session.receipt(response, doc.documentId));
    }

    boolean save(String id) {
      try {
        fence.recordProviderId(id);
        return true;
      } catch (CheckpointException | DispatchNotAllowedException unavailable) {
        return false;
      }
    }

    MutationAttempt<CreateDocumentOutput> confirm(boolean earlier) throws InterruptedException {
      try {
        DocsClient.Exchange response =
            session.readDrive(DriveCreateRequest.lookupPath(key), attemptEnd);
        if (response.success() && response.body != null) {
          DriveDocumentLookup lookup = DriveDocumentLookup.decode(response.body);
          if (!lookup.incomplete && lookup.earliest != null && safe(lookup.earliest)) {
            if (!earlier) save(lookup.earliest.documentId);
            return created(lookup.earliest, earlier, response);
          }
        }
      } catch (IOException unavailable) {
        /* Lookup supplied no conclusive document. */
      }
      return null;
    }

    MutationAttempt<CreateDocumentOutput> accepted(String id, FailureKind kind, Receipt receipt)
        throws InterruptedException {
      boolean recorded = save(id.isEmpty() ? "dex:acceptedWithoutDocumentId" : id);
      MutationAttempt<CreateDocumentOutput> confirmed = confirm(false);
      return confirmed != null ? confirmed : unknown(!recorded, kind, receipt);
    }

    MutationAttempt<CreateDocumentOutput> reconcile(FailureKind kind, Receipt receipt)
        throws InterruptedException {
      MutationAttempt<CreateDocumentOutput> confirmed = confirm(false);
      return confirmed != null ? confirmed : unknown(lastSend, kind, receipt);
    }

    MutationAttempt<CreateDocumentOutput> throttled(FailureKind kind, Duration delay)
        throws InterruptedException {
      MutationAttempt<CreateDocumentOutput> confirmed = confirm(false);
      return confirmed != null ? confirmed : canResend(kind, delay);
    }

    MutationAttempt<CreateDocumentOutput> canResend(FailureKind kind, Duration delay) {
      try {
        fence.recordCanResend();
      } catch (CheckpointException | DispatchNotAllowedException unavailable) {
        return retry(FailureKind.AVAILABILITY, Duration.ZERO);
      }
      return retry(kind, delay);
    }
  }

  private static MutationAttempt<CreateDocumentOutput> beforeSend(Fence fence, FailureKind kind) {
    try {
      fence.recordNotSent();
    } catch (CheckpointException | DispatchNotAllowedException unavailable) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO);
    }
    return retry(kind, Duration.ZERO);
  }

  private static MutationAttempt<CreateDocumentOutput> unknown(
      boolean exhausted, FailureKind kind, Receipt receipt) {
    return exhausted
        ? MutationAttempt.uncertain(
            EMPTY, failure(kind, "document creation could not be confirmed"), receipt)
        : retry(kind, Duration.ZERO);
  }

  private static Failure failure(FailureKind kind, String reason) {
    return new Failure(kind, "google-docs", "createDocument", reason);
  }

  private static MutationAttempt<CreateDocumentOutput> retry(FailureKind kind, Duration delay) {
    return MutationAttempt.retry(
        failure(kind, "document creation requires another attempt"), delay);
  }

  private static MutationAttempt<CreateDocumentOutput> branch(
      String branch, FailureKind kind, String reason, Receipt receipt) {
    return MutationAttempt.branch(branch, EMPTY, receipt, failure(kind, reason));
  }
}
