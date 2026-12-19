// Local-only Gandr admission rule. Timed/HTTP HTML bytes are never rewritten.
import {canonicalDocument} from '../benchmarks/rendering/canonical/dom.mjs';
export const normalization = 'gandr-hydration-v1: numeric data-gs-node attributes; attribute-free numeric data-gs-text spans containing only text/comments';
export async function gandrDocument(page, html) {
  await page.setContent(html, {waitUntil:'domcontentloaded'});
  const normalized = await page.evaluate(() => {
    for (const element of document.querySelectorAll('[data-gs-node]')) {
      if (/^\d+$/.test(element.getAttribute('data-gs-node'))) element.removeAttribute('data-gs-node');
    }
    for (const element of document.querySelectorAll('span[data-gs-text]')) {
      if (element.attributes.length === 1 && /^\d+$/.test(element.getAttribute('data-gs-text')) &&
          [...element.childNodes].every(n => n.nodeType === Node.TEXT_NODE || n.nodeType === Node.COMMENT_NODE)) {
        element.replaceWith(...element.childNodes);
      }
    }
    return document.documentElement.outerHTML;
  });
  return canonicalDocument(page, normalized);
}
