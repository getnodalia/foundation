// SPDX-License-Identifier: MIT
// Pass the parsed coverage.json array. This function accepts one cluster,
// not a stream of code points or a substring of a family or flag.
export function makeEmojiSelector(rows) {
  const match = new Map(rows.map(([seq,,,form,,own]) => [seq, {form, own}]));
  return function select(cluster, emojiPresentation = false) {
    const item = match.get(cluster);
    if (!item || (item.form === 'unqualified' && !emojiPresentation)) return null;
    return item.own ? 'Nodalia Emoji Preview' : 'Twemoji Bridge';
  };
}
