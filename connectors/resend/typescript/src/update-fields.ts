// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type * as Models from './generated/models.js';

function isBlank(value: string): boolean {
  return typeof value !== 'string' || /^\p{White_Space}*$/u.test(value);
}
function selected(fields: Record<string, unknown>): Record<string, unknown> {
  if (!Object.keys(fields).length) throw new TypeError('no update fields selected');
  return fields;
}
export function updateContact(value: Models.UpdateContactInput): Record<string, unknown> {
  return { first_name: value.firstName, last_name: value.lastName, unsubscribed: value.unsubscribed };
}
export function updateSegment(value: Models.UpdateSegmentInput): Record<string, unknown> {
  if (isBlank(value.name)) throw new TypeError('invalid segment name');
  return { name: value.name };
}
export function updateTopic(value: Models.UpdateTopicInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if (value.name != null) {
    if (isBlank(value.name) || Buffer.byteLength(value.name) > 50) throw new TypeError('invalid topic name');
    fields.name = value.name;
  }
  if (value.description != null) {
    if (Buffer.byteLength(value.description) > 200) throw new TypeError('invalid topic description');
    fields.description = value.description;
  }
  if (value.visibility != null) {
    if (!['public', 'private', ''].includes(value.visibility))
      throw new TypeError('invalid topic visibility');
    fields.visibility = value.visibility;
  }
  return selected(fields);
}
export function updateInboxLabel(value: Models.UpdateInboxLabelInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if (value.name != null) {
    if (isBlank(value.name)) throw new TypeError('invalid label name');
    fields.name = value.name;
  }
  if (value.color != null) {
    if (value.color.length !== 7 || !/^#[0-9A-Fa-f]{6}$/.test(value.color))
      throw new TypeError('invalid label color');
    fields.color = value.color;
  }
  return selected(fields);
}
export function updateDomain(value: Models.UpdateDomainInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if (value.openTracking != null) fields.open_tracking = value.openTracking;
  if (value.clickTracking != null) fields.click_tracking = value.clickTracking;
  if (value.trackingSubdomain != null) {
    if (isBlank(value.trackingSubdomain)) throw new TypeError('invalid tracking subdomain');
    fields.tracking_subdomain = value.trackingSubdomain;
  }
  if (value.tls != null) {
    if (!['enforced', 'opportunistic'].includes(value.tls)) throw new TypeError('invalid TLS setting');
    fields.tls = value.tls;
  }
  const capabilities: Record<string, string> = {};
  for (const key of ['sending', 'receiving'] as const) {
    const setting = value[key];
    if (setting == null) continue;
    if (!['enabled', 'disabled'].includes(setting)) throw new TypeError('invalid domain capability');
    capabilities[key] = setting;
  }
  if (value.sending === 'disabled' && value.receiving === 'disabled')
    throw new TypeError('both domain capabilities are disabled');
  if (Object.keys(capabilities).length) fields.capabilities = capabilities;
  return selected(fields);
}

export function updateInbox(value: Models.UpdateInboxInput): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  if (value.name != null) {
    if (isBlank(value.name)) throw new TypeError('invalid inbox name');
    fields.name = value.name;
  }
  if (value.fromName != null) fields.from_name = value.fromName;
  return selected(fields);
}
