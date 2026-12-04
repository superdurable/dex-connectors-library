// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { AuthorPostsFlow } from '../examples/post-inspection/author-posts.js';
import { PostInspectionFlow } from '../examples/post-inspection/flow.js';
import { newConnection, newConnectionWithOperations } from '../src/index.js';
import { Mock } from '../src/mock.js';

it('keeps Post-only bindings usable alongside a complete scripted connection', () => {
  const complete = new Mock('x-twitter').connection();
  const postOnly = { getPost: () => complete.operations.getPost() };
  for (const bind of [newConnection, newConnectionWithOperations]) {
    const binding = bind(postOnly, complete.reference);
    expect(binding.operations.getPost()).toBe(complete.operations.getPost());
    expect(new PostInspectionFlow(binding).getFlowType()).toBe('XPostInspectionTypeScript');
    expect(() => binding.operations.getUser()).toThrow('getUser is not bound');
  }
  expect(new AuthorPostsFlow(complete).getFlowType()).toBe('XRecentAuthorPostsTypeScript');
});
