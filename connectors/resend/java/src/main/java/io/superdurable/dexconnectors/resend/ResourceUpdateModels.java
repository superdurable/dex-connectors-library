// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.ResourceDeletionModels.DeletedSuppression;

/** Typed update requests and resource identifiers returned by Resend. */
public final class ResourceUpdateModels {
    private ResourceUpdateModels() {}

    /** Wire fields for UpdateContactInput. */
    public static final class UpdateContactInput {
        /** IDOrEmail is the contact ID or email address. */
        @JsonProperty("idOrEmail")
        public final String idOrEmail;

        /** FirstName is the contact's given name; blank clears it. */
        @JsonProperty("firstName")
        public final String firstName;

        /** LastName is the contact's family name; blank clears it. */
        @JsonProperty("lastName")
        public final String lastName;

        /** Unsubscribed is the desired global subscription state. */
        @JsonProperty("unsubscribed")
        public final boolean unsubscribed;

        /** Restore UpdateContactInput from wire fields. */
        @JsonCreator
        public UpdateContactInput(
                @JsonProperty("idOrEmail") String idOrEmail,
                @JsonProperty("firstName") String firstName,
                @JsonProperty("lastName") String lastName,
                @JsonProperty("unsubscribed") boolean unsubscribed) {
            this.idOrEmail = idOrEmail == null ? "" : idOrEmail;
            this.firstName = firstName == null ? "" : firstName;
            this.lastName = lastName == null ? "" : lastName;
            this.unsubscribed = unsubscribed;
        }
    }

    /** Wire fields for ContactReference. */
    public static final class ContactReference {
        /** ID is the changed contact's stable identifier. */
        @JsonProperty("id")
        public final String id;

        /** Restore ContactReference from wire fields. */
        @JsonCreator
        public ContactReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateDomainInput. */
    public static final class UpdateDomainInput {
        /** ID is the domain ID from Resend's Domains page. */
        @JsonProperty("id")
        public final String id;

        /** OpenTracking sets whether email opens are tracked. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("openTracking")
        public final Boolean openTracking;

        /** ClickTracking sets whether link clicks are tracked. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("clickTracking")
        public final Boolean clickTracking;

        /** TrackingSubdomain is the desired DNS label for tracking links. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("trackingSubdomain")
        public final String trackingSubdomain;

        /** TLS is opportunistic or enforced. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("tls")
        public final String tls;

        /** Sending is enabled or disabled; nil preserves the current capability. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("sending")
        public final String sending;

        /** Receiving is enabled or disabled; nil preserves the current capability. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("receiving")
        public final String receiving;

        /** Restore UpdateDomainInput from wire fields. */
        @JsonCreator
        public UpdateDomainInput(
                @JsonProperty("id") String id,
                @JsonProperty("openTracking") Boolean openTracking,
                @JsonProperty("clickTracking") Boolean clickTracking,
                @JsonProperty("trackingSubdomain") String trackingSubdomain,
                @JsonProperty("tls") String tls,
                @JsonProperty("sending") String sending,
                @JsonProperty("receiving") String receiving) {
            this.id = id == null ? "" : id;
            this.openTracking = openTracking;
            this.clickTracking = clickTracking;
            this.trackingSubdomain = trackingSubdomain;
            this.tls = tls;
            this.sending = sending;
            this.receiving = receiving;
        }
    }

    /** Wire fields for UpdateSegmentInput. */
    public static final class UpdateSegmentInput {
        /** ID is the segment ID. */
        @JsonProperty("id")
        public final String id;

        /** Name is the replacement segment name. */
        @JsonProperty("name")
        public final String name;

        /** Restore UpdateSegmentInput from wire fields. */
        @JsonCreator
        public UpdateSegmentInput(
                @JsonProperty("id") String id, @JsonProperty("name") String name) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
        }
    }

    /** Wire fields for SegmentReference. */
    public static final class SegmentReference {
        /** ID is the stable provider segment ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore SegmentReference from wire fields. */
        @JsonCreator
        public SegmentReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateTopicInput. */
    public static final class UpdateTopicInput {
        /** ID is the topic ID. */
        @JsonProperty("id")
        public final String id;

        /** Name changes the topic name when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("name")
        public final String name;

        /** Description changes the description when non-nil; blank clears it. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("description")
        public final String description;

        /** Visibility changes public or private visibility when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("visibility")
        public final String visibility;

        /** Restore UpdateTopicInput from wire fields. */
        @JsonCreator
        public UpdateTopicInput(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("description") String description,
                @JsonProperty("visibility") String visibility) {
            this.id = id == null ? "" : id;
            this.name = name;
            this.description = description;
            this.visibility = visibility;
        }
    }

    /** Wire fields for TopicReference. */
    public static final class TopicReference {
        /** ID is the stable provider topic ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore TopicReference from wire fields. */
        @JsonCreator
        public TopicReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateInboxLabelInput. */
    public static final class UpdateInboxLabelInput {
        /** InboxID is the inbox ID or email address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** LabelID is the label ID. */
        @JsonProperty("labelId")
        public final String labelId;

        /** Name replaces the label name when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("name")
        public final String name;

        /** Color replaces the #RRGGBB color when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("color")
        public final String color;

        /** Restore UpdateInboxLabelInput from wire fields. */
        @JsonCreator
        public UpdateInboxLabelInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("labelId") String labelId,
                @JsonProperty("name") String name,
                @JsonProperty("color") String color) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.labelId = labelId == null ? "" : labelId;
            this.name = name;
            this.color = color;
        }
    }

    /** Wire fields for InboxLabelReference. */
    public static final class InboxLabelReference {
        /** ID is the provider label ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore InboxLabelReference from wire fields. */
        @JsonCreator
        public InboxLabelReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateInboxInput. */
    public static final class UpdateInboxInput {
        /** ID is the inbox ID or email address. */
        @JsonProperty("id")
        public final String id;

        /** Name replaces the internal name when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("name")
        public final String name;

        /** FromName replaces the recipient-visible name; blank clears it. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("fromName")
        public final String fromName;

        /** Restore UpdateInboxInput from wire fields. */
        @JsonCreator
        public UpdateInboxInput(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("fromName") String fromName) {
            this.id = id == null ? "" : id;
            this.name = name;
            this.fromName = fromName;
        }
    }

    /** Wire fields for InboxReference. */
    public static final class InboxReference {
        /** ID is the provider inbox ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore InboxReference from wire fields. */
        @JsonCreator
        public InboxReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateInboxAgentInput. */
    public static final class UpdateInboxAgentInput {
        /** InboxID is the inbox ID or email address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** Instructions replaces the agent instructions when non-nil; do not include secrets. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("instructions")
        public final String instructions;

        /** ClearInstructions removes existing instructions. */
        @JsonProperty("clearInstructions")
        public final boolean clearInstructions;

        /** Tone replaces the agent's writing tone when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("tone")
        public final String tone;

        /** ClearTone removes an existing tone. */
        @JsonProperty("clearTone")
        public final boolean clearTone;

        /** Actions replaces the enabled action set when non-nil; empty disables all. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("actions")
        public final java.util.List<String> actions;

        /** Restore UpdateInboxAgentInput from wire fields. */
        @JsonCreator
        public UpdateInboxAgentInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("instructions") String instructions,
                @JsonProperty("clearInstructions") boolean clearInstructions,
                @JsonProperty("tone") String tone,
                @JsonProperty("clearTone") boolean clearTone,
                @JsonProperty("actions") java.util.List<String> actions) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.instructions = instructions;
            this.clearInstructions = clearInstructions;
            this.tone = tone;
            this.clearTone = clearTone;
            this.actions = actions;
        }
    }

    /** Wire fields for InboxAgentReference. */
    public static final class InboxAgentReference {
        /** ID is the provider agent ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore InboxAgentReference from wire fields. */
        @JsonCreator
        public InboxAgentReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateBroadcastInput. */
    public static final class UpdateBroadcastInput {
        /** ID is the draft broadcast ID. */
        @JsonProperty("id")
        public final String id;

        /** Name replaces the draft name when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("name")
        public final String name;

        /** SegmentID replaces the target segment when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("segmentId")
        public final String segmentId;

        /** From replaces the verified sender when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("from")
        public final String from;

        /** Subject replaces the subject when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("subject")
        public final String subject;

        /** ReplyTo replaces reply addresses when non-nil; an empty slice clears them. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("replyTo")
        public final java.util.List<String> replyTo;

        /** PreviewText replaces preview text when non-nil; blank clears it. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("previewText")
        public final String previewText;

        /** HTML replaces the HTML body when non-nil; blank clears it. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("html")
        public final String html;

        /** Text replaces the plain-text body when non-nil; blank clears it. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("text")
        public final String text;

        /** TopicID replaces the topic scope when non-nil; blank clears it. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("topicId")
        public final String topicId;

        /** Restore UpdateBroadcastInput from wire fields. */
        @JsonCreator
        public UpdateBroadcastInput(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("segmentId") String segmentId,
                @JsonProperty("from") String from,
                @JsonProperty("subject") String subject,
                @JsonProperty("replyTo") java.util.List<String> replyTo,
                @JsonProperty("previewText") String previewText,
                @JsonProperty("html") String html,
                @JsonProperty("text") String text,
                @JsonProperty("topicId") String topicId) {
            this.id = id == null ? "" : id;
            this.name = name;
            this.segmentId = segmentId;
            this.from = from;
            this.subject = subject;
            this.replyTo = replyTo;
            this.previewText = previewText;
            this.html = html;
            this.text = text;
            this.topicId = topicId;
        }
    }

    /** Wire fields for UpdateWebhookInput. */
    public static final class UpdateWebhookInput {
        /** ID is the webhook ID. */
        @JsonProperty("id")
        public final String id;

        /** Endpoint replaces the receiver URL when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("endpoint")
        public final String endpoint;

        /** Events replaces subscriptions when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("events")
        public final java.util.List<String> events;

        /** Status is enabled or disabled when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("status")
        public final String status;

        /** Restore UpdateWebhookInput from wire fields. */
        @JsonCreator
        public UpdateWebhookInput(
                @JsonProperty("id") String id,
                @JsonProperty("endpoint") String endpoint,
                @JsonProperty("events") java.util.List<String> events,
                @JsonProperty("status") String status) {
            this.id = id == null ? "" : id;
            this.endpoint = endpoint;
            this.events = events;
            this.status = status;
        }
    }

    /** Wire fields for WebhookReference. */
    public static final class WebhookReference {
        /** ID is the provider webhook ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore WebhookReference from wire fields. */
        @JsonCreator
        public WebhookReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateInboxDraftInput. */
    public static final class UpdateInboxDraftInput {
        /** InboxID is the inbox ID or address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** DraftID is the draft ID. */
        @JsonProperty("draftId")
        public final String draftId;

        /** To replaces recipients when non-nil; empty clears them. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("to")
        public final java.util.List<String> to;

        /** Cc replaces CC recipients when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("cc")
        public final java.util.List<String> cc;

        /** Bcc replaces BCC recipients when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("bcc")
        public final java.util.List<String> bcc;

        /** Subject replaces the subject when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("subject")
        public final String subject;

        /** Text replaces the plain-text body when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("text")
        public final String text;

        /** Html replaces the HTML body when non-nil. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("html")
        public final String html;

        /** Restore UpdateInboxDraftInput from wire fields. */
        @JsonCreator
        public UpdateInboxDraftInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("draftId") String draftId,
                @JsonProperty("to") java.util.List<String> to,
                @JsonProperty("cc") java.util.List<String> cc,
                @JsonProperty("bcc") java.util.List<String> bcc,
                @JsonProperty("subject") String subject,
                @JsonProperty("text") String text,
                @JsonProperty("html") String html) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.draftId = draftId == null ? "" : draftId;
            this.to = to;
            this.cc = cc;
            this.bcc = bcc;
            this.subject = subject;
            this.text = text;
            this.html = html;
        }
    }

    /** Wire fields for InboxDraftReference. */
    public static final class InboxDraftReference {
        /** ID is the provider draft ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore InboxDraftReference from wire fields. */
        @JsonCreator
        public InboxDraftReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateEventInput. */
    public static final class UpdateEventInput {
        /** Identifier is the event ID or name. */
        @JsonProperty("identifier")
        public final String identifier;

        /** Schema replaces the flat field map when non-nil. */
        @JsonProperty("schema")
        public final java.util.Map<String, String> schema;

        /** ClearSchema removes the provider schema instead of replacing it. */
        @JsonInclude(JsonInclude.Include.NON_DEFAULT)
        @JsonProperty("clearSchema")
        public final boolean clearSchema;

        /** Restore UpdateEventInput from wire fields. */
        @JsonCreator
        public UpdateEventInput(
                @JsonProperty("identifier") String identifier,
                @JsonProperty("schema") java.util.Map<String, String> schema,
                @JsonProperty("clearSchema") boolean clearSchema) {
            this.identifier = identifier == null ? "" : identifier;
            this.schema = schema;
            this.clearSchema = clearSchema;
        }
    }

    /** Wire fields for EventReference. */
    public static final class EventReference {
        /** ID is the provider event ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore EventReference from wire fields. */
        @JsonCreator
        public EventReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Wire fields for UpdateScheduledEmailInput. */
    public static final class UpdateScheduledEmailInput {
        /** ID is the scheduled email ID. */
        @JsonProperty("id")
        public final String id;

        /** ScheduledAt is an RFC 3339 timestamp in the future. */
        @JsonProperty("scheduledAt")
        public final String scheduledAt;

        /** Restore UpdateScheduledEmailInput from wire fields. */
        @JsonCreator
        public UpdateScheduledEmailInput(
                @JsonProperty("id") String id, @JsonProperty("scheduledAt") String scheduledAt) {
            this.id = id == null ? "" : id;
            this.scheduledAt = scheduledAt == null ? "" : scheduledAt;
        }
    }

    /** Wire fields for UpdateContactPropertyInput. */
    public static final class UpdateContactPropertyInput {
        /** ID is the property ID. */
        @JsonProperty("id")
        public final String id;

        /** FallbackValue is a string or number matching the property's type. */
        @JsonProperty("fallbackValue")
        public final JsonNode fallbackValue;

        /** Restore UpdateContactPropertyInput from wire fields. */
        @JsonCreator
        public UpdateContactPropertyInput(
                @JsonProperty("id") String id,
                @JsonProperty("fallbackValue") JsonNode fallbackValue) {
            this.id = id == null ? "" : id;
            this.fallbackValue = fallbackValue;
        }
    }

    /** Wire fields for ContactPropertyReference. */
    public static final class ContactPropertyReference {
        /** ID is the stable provider property ID. */
        @JsonProperty("id")
        public final String id;

        /** Restore ContactPropertyReference from wire fields. */
        @JsonCreator
        public ContactPropertyReference(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** One topic ID and its subscription preference. */
    public static final class ContactTopicSubscription {
        /** The topic ID. */
        @JsonProperty("id")
        public final String id;

        /** The subscription preference. */
        @JsonProperty("subscription")
        public final String subscription;

        /** Restore ContactTopicSubscription from Dex wire fields. */
        @JsonCreator
        public ContactTopicSubscription(
                @JsonProperty("id") String id, @JsonProperty("subscription") String subscription) {
            this.id = id == null ? "" : id;
            this.subscription = subscription == null ? "" : subscription;
        }
    }

    /** Replaces topic subscriptions for a contact. */
    public static final class UpdateContactTopicsInput {
        /** The contact ID or email address. */
        @JsonProperty("contactId")
        public final String contactId;

        /** The desired topic subscriptions, in order. */
        @JsonProperty("topics")
        public final java.util.List<ContactTopicSubscription> topics;

        /** Restore UpdateContactTopicsInput from Dex wire fields. */
        @JsonCreator
        public UpdateContactTopicsInput(
                @JsonProperty("contactId") String contactId,
                @JsonProperty("topics") java.util.List<ContactTopicSubscription> topics) {
            this.contactId = contactId == null ? "" : contactId;
            this.topics = topics == null ? java.util.Collections.emptyList() : topics;
        }
    }

    /** The contact ID and topic subscriptions confirmed by Resend. */
    public static final class UpdatedContactTopics {
        /** The provider contact ID. */
        @JsonProperty("contact_id")
        public final String contactId;

        /** The topic subscriptions returned by Resend. */
        @JsonProperty("topics")
        public final java.util.List<ContactTopicSubscription> topics;

        /** Restore UpdatedContactTopics from Dex wire fields. */
        @JsonCreator
        public UpdatedContactTopics(
                @JsonProperty("contact_id") String contactId,
                @JsonProperty("topics") java.util.List<ContactTopicSubscription> topics) {
            this.contactId = contactId == null ? "" : contactId;
            this.topics = topics == null ? java.util.Collections.emptyList() : topics;
        }
    }

    /** Resend wire fields for UpdateTemplateInput. */
    public static final class UpdateTemplateInput {
        /** Template ID or alias. */
        @JsonProperty("id")
        public final String id;

        /** Selected replacement name. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("name")
        public final String name;

        /** Selected lookup alias. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("alias")
        public final String alias;

        /** Selected sender address. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("from")
        public final String from;

        /** Selected subject. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("subject")
        public final String subject;

        /** Reply addresses, including an empty list to clear them. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("replyTo")
        public final java.util.List<String> replyTo;

        /** Selected HTML body. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("html")
        public final String html;

        /** Selected plain text body. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("text")
        public final String text;

        /** Replaces all placeholders when present. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("variables")
        public final java.util.List<TemplateVariable> variables;

        /** Construct UpdateTemplateInput from its provider fields. */
        @JsonCreator
        public UpdateTemplateInput(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("alias") String alias,
                @JsonProperty("from") String from,
                @JsonProperty("subject") String subject,
                @JsonProperty("replyTo") java.util.List<String> replyTo,
                @JsonProperty("html") String html,
                @JsonProperty("text") String text,
                @JsonProperty("variables") java.util.List<TemplateVariable> variables) {
            this.id = id;
            this.name = name;
            this.alias = alias;
            this.from = from;
            this.subject = subject;
            this.replyTo = replyTo;
            this.html = html;
            this.text = text;
            this.variables = variables;
        }
    }

    /** Resend wire fields for TemplateVariable. */
    public static final class TemplateVariable {
        /** Placeholder name. */
        @JsonProperty("key")
        public final String key;

        /** Provider placeholder type. */
        @JsonProperty("type")
        public final String type;

        /** Optional provider JSON fallback, including an explicit JSON null. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("fallback_value")
        public final JsonNode fallbackValue;

        /** Construct TemplateVariable from its provider fields. */
        public TemplateVariable(
                @JsonProperty("key") String key,
                @JsonProperty("type") String type,
                @JsonProperty("fallback_value") JsonNode fallbackValue) {
            this.key = key;
            this.type = type;
            this.fallbackValue = fallbackValue;
        }

        @JsonCreator(mode = JsonCreator.Mode.DELEGATING)
        static TemplateVariable fromFields(JsonNode input) {
            return new TemplateVariable(
                    ResendClient.text(ResendClient.field(input, "key")),
                    ResendClient.text(ResendClient.field(input, "type")),
                    ResendClient.field(input, "fallback_value"));
        }
    }

    /** Resend wire fields for UpdateAutomationInput. */
    public static final class UpdateAutomationInput {
        /** Automation ID. */
        @JsonProperty("id")
        public final String id;

        /** Selected replacement name. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("name")
        public final String name;

        /** Selected enabled or disabled state. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("status")
        public final String status;

        /** Replacement graph nodes, supplied with connections. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("steps")
        public final java.util.List<AutomationStep> steps;

        /** Replacement graph edges, including an empty list. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("connections")
        public final java.util.List<AutomationConnection> connections;

        /** Construct UpdateAutomationInput from its provider fields. */
        @JsonCreator
        public UpdateAutomationInput(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("status") String status,
                @JsonProperty("steps") java.util.List<AutomationStep> steps,
                @JsonProperty("connections") java.util.List<AutomationConnection> connections) {
            this.id = id;
            this.name = name;
            this.status = status;
            this.steps = steps;
            this.connections = connections;
        }
    }

    /** Resend wire fields for AutomationStep. */
    public static final class AutomationStep {
        /** Unique graph node identifier. */
        @JsonProperty("key")
        public final String key;

        /** Provider node type. */
        @JsonProperty("type")
        public final String type;

        /** Required JSON value configuring this node. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("config")
        public final JsonNode config;

        /** Construct AutomationStep from its provider fields. */
        public AutomationStep(
                @JsonProperty("key") String key,
                @JsonProperty("type") String type,
                @JsonProperty("config") JsonNode config) {
            this.key = key;
            this.type = type;
            this.config = config;
        }

        @JsonCreator(mode = JsonCreator.Mode.DELEGATING)
        static AutomationStep fromFields(JsonNode input) {
            return new AutomationStep(
                    ResendClient.text(ResendClient.field(input, "key")),
                    ResendClient.text(ResendClient.field(input, "type")),
                    ResendClient.field(input, "config"));
        }
    }

    /** Resend wire fields for AutomationConnection. */
    public static final class AutomationConnection {
        /** Source node key. */
        @JsonProperty("from")
        public final String from;

        /** Destination node key. */
        @JsonProperty("to")
        public final String to;

        /** Optional connection condition. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        @JsonProperty("type")
        public final String type;

        /** Construct AutomationConnection from its provider fields. */
        @JsonCreator
        public AutomationConnection(
                @JsonProperty("from") String from,
                @JsonProperty("to") String to,
                @JsonProperty("type") String type) {
            this.from = from;
            this.to = to;
            this.type = type;
        }
    }

    /** Resend wire fields for AutomationReference. */
    public static final class AutomationReference {
        /** Stable Resend automation identifier. */
        @JsonProperty("id")
        public final String id;

        /** Construct AutomationReference from its provider fields. */
        @JsonCreator
        public AutomationReference(@JsonProperty("id") String id) {
            this.id = id;
        }
    }

    /** Resend wire fields for BatchRemoveSuppressionsInput. */
    public static final class BatchRemoveSuppressionsInput {
        /** Select suppressions by email address. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        @JsonProperty("emails")
        public final java.util.List<String> emails;

        /** Select suppressions by provider ID. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        @JsonProperty("ids")
        public final java.util.List<String> ids;

        /** Construct BatchRemoveSuppressionsInput from its provider fields. */
        @JsonCreator
        public BatchRemoveSuppressionsInput(
                @JsonProperty("emails") java.util.List<String> emails,
                @JsonProperty("ids") java.util.List<String> ids) {
            this.emails = emails;
            this.ids = ids;
        }
    }

    /** Resend wire fields for RemovedSuppressionBatch. */
    public static final class RemovedSuppressionBatch {
        /** Removal acknowledgements in provider order. */
        @JsonProperty("data")
        public final java.util.List<DeletedSuppression> data;

        /** Construct RemovedSuppressionBatch from its provider fields. */
        @JsonCreator
        public RemovedSuppressionBatch(
                @JsonProperty("data") java.util.List<DeletedSuppression> data) {
            this.data = data;
        }
    }
}
