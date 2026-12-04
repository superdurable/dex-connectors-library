// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/** Decode a West.cn GBK response using the registrar’s two-byte character mapping. */
export function decodeDomainPage(body: Uint8Array): string {
  // GBK permits two-byte pairs and the single-byte euro. GB18030 also accepts four-byte sequences and private-use extensions.
  const bytes = Buffer.allocUnsafe(body.length * 2);
  let written = 0;
  for (let index = 0; index < body.length; index++) {
    const lead = body[index]!;
    if (lead < 128) bytes[written++] = lead;
    else if (lead === 128) { bytes[written++] = 0xa2; bytes[written++] = 0xe3; }
    else {
      const trail = body[index + 1];
      if (lead === 255 || trail === undefined || trail < 0x40 || trail >= 0xff || trail === 0x7f) bytes[written++] = 0xff;
      else {
        index++;
        const space = lead === 0xa3 && trail === 0xa0;
        bytes[written++] = space ? 0xa1 : lead;
        bytes[written++] = space ? 0xa1 : trail;
      }
    }
  }
  return new TextDecoder('gb18030').decode(bytes.subarray(0, written)).replace(/[\ue000-\uf8ff\ufe10-\ufe19\u9fb4-\u9fbb\u1e3f]/gu, '\ufffd');
}
