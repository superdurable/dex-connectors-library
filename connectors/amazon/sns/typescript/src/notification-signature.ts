// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { X509Certificate, verify as verifySignature } from 'node:crypto';
import * as tls from 'node:tls';
import { Certificate, CertificateChainValidationEngine } from 'pkijs';
import {
  WebhookVerificationUnavailableError,
  type WebhookRequest,
} from '@superdurable/connectors-sdk/webhooktrigger';
import type { TriggerEvent } from '@superdurable/connectors-sdk';
import type { AmazonSNSClient } from './client.js';
import type { SNSNotification } from './trigger.js';

export const topicARNPattern =
  /^arn:aws(?:-us-gov|-cn)?:sns:([a-z0-9-]+):[0-9]{12}:[A-Za-z0-9_-]{1,256}(?:\.fifo)?$/;
const names = [
  'Type',
  'TopicArn',
  'MessageId',
  'Timestamp',
  'Message',
  'Signature',
  'SignatureVersion',
  'SigningCertURL',
  'Subject',
  'SubscribeURL',
  'Token',
] as const;
type Envelope = Record<Exclude<(typeof names)[number], 'Subject'>, string> & { Subject?: string };

function parseEnvelope(body: Uint8Array): Envelope {
  const raw: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) throw new TypeError('Invalid SNS envelope');
  const fields: Partial<Envelope> = {};
  for (const [name, value] of Object.entries(raw)) {
    const canonical = names.find((key) => key.toLowerCase() === name.toLowerCase());
    if (!canonical) continue;
    if (value === null) {
      if (canonical === 'Subject') delete fields.Subject;
    } else if (typeof value === 'string') fields[canonical] = value;
    else throw new TypeError('Invalid SNS field type');
  }
  if (
    !fields.Type ||
    !['Notification', 'SubscriptionConfirmation', 'UnsubscribeConfirmation'].includes(fields.Type) ||
    !fields.MessageId ||
    Buffer.byteLength(fields.MessageId) > 128 ||
    !fields.TopicArn ||
    !topicARNPattern.test(fields.TopicArn) ||
    !fields.Message ||
    !fields.Signature ||
    !fields.SigningCertURL ||
    !fields.Timestamp ||
    !['1', '2'].includes(fields.SignatureVersion ?? '') ||
    (fields.Type !== 'Notification' && !(fields.SubscribeURL && fields.Token))
  )
    throw new TypeError('Invalid SNS message');
  publicationTime(fields.Timestamp);
  return fields as Envelope;
}

function publicationTime(text: string): { occurredAt: Date; publishedAt: string } {
  const match = /^(\d{4})-(\d\d)-(\d\d)T(\d{1,2}):(\d\d):(\d\d)(?:[.,](\d+))?(Z|([+-])(\d\d):(\d\d))$/.exec(
    text,
  );
  if (!match || match[0] !== text) throw new TypeError('Invalid SNS timestamp');
  const [, year, month, day, hour, minute, second, fraction, zone, sign, offsetHour, offsetMinute] = match;
  const clock = new Date(0);
  clock.setUTCFullYear(Number(year), Number(month) - 1, Number(day));
  if (
    clock.getUTCMonth() !== Number(month) - 1 ||
    clock.getUTCDate() !== Number(day) ||
    Number(hour) > 23 ||
    Number(minute) > 59 ||
    Number(second) > 59 ||
    Number(offsetHour) > 24 ||
    Number(offsetMinute) > 60
  )
    throw new TypeError('Invalid SNS timestamp fields');
  const digits = (fraction ?? '').slice(0, 9).replace(/0+$/, '');
  clock.setUTCHours(Number(hour), Number(minute), Number(second), Number(digits.padEnd(3, '0').slice(0, 3)));
  const offset =
    zone === 'Z' ? 0 : (Number(offsetHour) * 60 + Number(offsetMinute)) * (sign === '-' ? -1 : 1);
  const occurredAt = new Date(clock.getTime() - offset * 60_000);
  return {
    occurredAt,
    publishedAt: occurredAt.toISOString().replace(/\.\d{3}Z$/, (digits ? '.' + digits : '') + 'Z'),
  };
}

export function decodeNotification(request: WebhookRequest): TriggerEvent<SNSNotification> | undefined {
  const m = parseEnvelope(request.body);
  if (m.Type !== 'Notification') return undefined;
  const { occurredAt, publishedAt } = publicationTime(m.Timestamp);
  return {
    id: m.MessageId,
    occurredAt,
    payload: {
      messageID: m.MessageId,
      topicARN: m.TopicArn,
      message: m.Message,
      ...(m.Subject ? { subject: m.Subject } : {}),
      publishedAt,
    },
  };
}

function regionalURL(value: string, region: string, certificate: boolean): URL {
  const host = 'sns.' + region + '.amazonaws.com' + (region.startsWith('cn-') ? '.cn' : '');
  const prefix = 'https://' + host + '/';
  if (!value.startsWith(prefix) || /[\s\\#]/u.test(value)) throw new TypeError('Invalid regional SNS URL');
  const url = new URL(value);
  const rawPath = value.slice(prefix.length - 1).split('?')[0]!;
  if (
    certificate
      ? !/^\/SimpleNotificationService-[A-Fa-f0-9]{32}\.pem$/.test(decodeURIComponent(rawPath)) ||
        !!url.search
      : rawPath !== '/'
  )
    throw new TypeError('Invalid regional SNS path');
  return url;
}

function canonicalBytes(m: Envelope): Buffer {
  const selected: (keyof Envelope)[] = ['Message', 'MessageId'];
  if (m.Type !== 'Notification') selected.push('SubscribeURL');
  else if (m.Subject !== undefined) selected.push('Subject');
  selected.push('Timestamp');
  if (m.Type !== 'Notification') selected.push('Token');
  selected.push('TopicArn', 'Type');
  return Buffer.from(selected.map((key) => key + '\n' + m[key] + '\n').join(''));
}

export class NotificationVerifier {
  private authorities?: Certificate[];
  constructor(
    private readonly client: AmazonSNSClient,
    private readonly activeTopics: ReadonlyMap<string, number>,
  ) {}

  async verify(request: WebhookRequest, signal: AbortSignal): Promise<void> {
    const m = parseEnvelope(request.body);
    if (!this.activeTopics.has(m.TopicArn) || m.TopicArn.split(':')[3] !== this.client.region)
      throw new TypeError('SNS topic has no active regional binding');
    for (const [header, value] of [
      ['x-amz-sns-topic-arn', m.TopicArn],
      ['x-amz-sns-message-id', m.MessageId],
      ['x-amz-sns-message-type', m.Type],
    ] as const) {
      const headerValue = request.headers[header];
      if ((Array.isArray(headerValue) ? headerValue[0] : headerValue) !== value)
        throw new TypeError('SNS headers differ from signed body');
    }
    const url = regionalURL(m.SigningCertURL, this.client.region, true);
    let certificate: X509Certificate;
    try {
      const pem = await this.get(url, signal, true);
      if (!pem.toString('utf8').includes('-----BEGIN CERTIFICATE-----'))
        throw new Error('Expected SNS PEM certificate');
      certificate = new X509Certificate(pem);
      await this.verifyTrust(certificate);
    } catch (error) {
      throw new WebhookVerificationUnavailableError(error);
    }
    const encoded = m.Signature.replace(/[\r\n]/g, '');
    if (
      certificate.publicKey.asymmetricKeyType !== 'rsa' ||
      !/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(encoded) ||
      !verifySignature(
        m.SignatureVersion === '2' ? 'RSA-SHA256' : 'RSA-SHA1',
        canonicalBytes(m),
        certificate.publicKey,
        Buffer.from(encoded, 'base64'),
      )
    )
      throw new TypeError('Invalid SNS signature');
    if (m.Type === 'SubscriptionConfirmation') {
      const confirmation = regionalURL(m.SubscribeURL, this.client.region, false);
      if (
        confirmation.searchParams.get('Action') !== 'ConfirmSubscription' ||
        confirmation.searchParams.get('Token') !== m.Token ||
        confirmation.searchParams.get('TopicArn') !== m.TopicArn
      )
        throw new TypeError('Invalid signed SNS confirmation');
      try {
        await this.get(confirmation, signal, false);
      } catch (error) {
        throw new WebhookVerificationUnavailableError(error);
      }
    }
  }

  private async verifyTrust(certificate: X509Certificate): Promise<void> {
    this.authorities ??= (
      this.client.certificateAuthorities ??
      tls.getCACertificates?.('default') ??
      tls.rootCertificates
    ).map((pem) => Certificate.fromBER(Uint8Array.from(new X509Certificate(pem).raw)));
    const leaf = Certificate.fromBER(Uint8Array.from(certificate.raw));
    const chain = new CertificateChainValidationEngine({
      certs: [leaf],
      trustedCerts: this.authorities,
      checkDate: this.client.now(),
      async findIssuer(cert, engine, crypto) {
        const issuers = await engine.defaultFindIssuer(cert, engine, crypto);
        if (issuers.length) return issuers;
        // Some SNS-compatible CAs identify issuers by name and serial instead of a key identifier.
        for (const anchor of engine.trustedCerts) {
          if (cert.issuer.isEqual(anchor.subject) && (await cert.verify(anchor, crypto)))
            issuers.push(anchor);
        }
        return issuers;
      },
    });
    const result = await chain.verify();
    const organization = certificate.toLegacyObject().subject.O;
    if (
      !result.result ||
      !(Array.isArray(organization) ? organization : [organization]).some((value) =>
        value?.includes('Amazon'),
      )
    )
      throw new TypeError('Untrusted SNS signing certificate');
  }

  private async get(url: URL, signal: AbortSignal, certificate: boolean): Promise<Buffer> {
    const response = await this.client.webhookFetch(url, {
      method: 'GET',
      redirect: 'error',
      credentials: 'omit',
      signal: AbortSignal.any([signal, AbortSignal.timeout(this.client.timeoutMs)]),
    });
    const reader = response.body?.getReader();
    try {
      if (response.status !== 200) throw new TypeError('SNS endpoint unavailable');
      const chunks: Uint8Array[] = [];
      let size = 0;
      while (reader) {
        const next = await reader.read();
        if (next.done) break;
        size += next.value.byteLength;
        if (certificate) {
          if (size > 65_536) throw new TypeError('SNS signing certificate too large');
          chunks.push(next.value);
        } else if (size >= 4096) break;
      }
      return Buffer.concat(chunks);
    } finally {
      await reader?.cancel();
    }
  }
}
