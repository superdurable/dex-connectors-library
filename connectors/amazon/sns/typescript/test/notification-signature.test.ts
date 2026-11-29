// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { SecretString } from '@superdurable/connectors-sdk';
import { WebhookVerificationUnavailableError } from '@superdurable/connectors-sdk/webhooktrigger';
import { expect, it } from 'vitest';
import { AmazonSNSClient } from '../src/index.js';
import { decodeNotification, NotificationVerifier } from '../src/notification-signature.js';

interface Scenario {
  name: string;
  message: string;
  status: number;
  requests: string[];
  outcome: string;
  region?: string;
  fields?: Record<string, string>;
  headers?: Record<string, string>;
  inactive?: boolean;
  untrusted?: boolean;
  expired?: boolean;
  certificateBody?: string;
  certificateStatus?: number;
  confirmationStatus?: number;
}
const fixture = JSON.parse(
  readFileSync(new URL('../../go/testdata/notification_signatures.json', import.meta.url), 'utf8'),
) as {
  verifiedAt: string;
  rootPEM: string;
  alternateRootPEM: string;
  alternateCertificates: Record<string, string>;
  certificatePEM: string;
  messages: Record<string, Record<string, string>>;
  cases: Scenario[];
};
it.each(fixture.cases)('$name', async (scenario) => {
  const message = { ...fixture.messages[scenario.message], ...scenario.fields };
  const headers = Object.fromEntries(
    Object.entries({
      'X-Amz-Sns-Topic-Arn': message.TopicArn,
      'X-Amz-Sns-Message-Type': message.Type,
      'X-Amz-Sns-Message-Id': message.MessageId,
      ...scenario.headers,
    }).map(([k, v]) => [k.toLowerCase(), v]),
  );
  const requests: string[] = [];
  const now = new Date(Date.parse(fixture.verifiedAt) + (scenario.expired ? 48 * 3600_000 : 0));
  const client = new AmazonSNSClient(
    { region: scenario.region ?? 'eu-west-1' },
    {
      resolve: async () => ({
        accessKeyId: new SecretString('inert'),
        secretAccessKey: new SecretString('inert'),
      }),
    },
    {
      now: () => now,
      certificateAuthorities: scenario.untrusted ? [] : [fixture.rootPEM, fixture.alternateRootPEM],
      webhookFetch: async (url, options) => {
        expect(options).toMatchObject({ method: 'GET', credentials: 'omit', redirect: 'error' });
        expect(options?.headers).toBeUndefined();
        if (String(url) === message.SigningCertURL) {
          requests.push('certificate');
          return new Response(
            scenario.certificateBody === 'invalid'
              ? 'invalid'
              : scenario.certificateBody === 'oversized'
                ? 'x'.repeat(65537)
                : (fixture.alternateCertificates[scenario.certificateBody ?? ''] ?? fixture.certificatePEM),
            {
              status: scenario.certificateStatus ?? 200,
              headers: { Location: 'https://example.invalid/redirect' },
            },
          );
        }
        expect(String(url)).toBe(message.SubscribeURL);
        requests.push('confirmation');
        return new Response('confirmed', { status: scenario.confirmationStatus ?? 200 });
      },
    },
  );
  const verifier = new NotificationVerifier(
    client,
    new Map(scenario.inactive ? [] : [[message.TopicArn!, 1]]),
  );
  const request = { url: '/', headers, body: Buffer.from(JSON.stringify(message)), receivedAt: now };
  let status = 200;
  try {
    await verifier.verify(request, new AbortController().signal);
  } catch (error) {
    status = error instanceof WebhookVerificationUnavailableError ? 503 : 400;
    if (status !== scenario.status) throw error;
  }
  expect(status).toBe(scenario.status);
  expect(requests).toEqual(scenario.requests);
  if (status === 200) {
    const event = decodeNotification(request);
    if (scenario.outcome === 'ignored') expect(event).toBeUndefined();
    else
      expect(event).toEqual({
        id: message.MessageId,
        occurredAt: new Date('2026-01-02T02:04:05.123Z'),
        payload: {
          messageID: message.MessageId,
          topicARN: message.TopicArn,
          message: message.Message,
          ...(message.Subject ? { subject: message.Subject } : {}),
          publishedAt: '2026-01-02T02:04:05.123456789Z',
        },
      });
  }
});
