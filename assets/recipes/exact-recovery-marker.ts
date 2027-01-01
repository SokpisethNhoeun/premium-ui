/**
 * Exact durable recovery target lookup. Keep the selector literal; token is
 * opaque data, not CSS syntax. Fail closed if the scoped owner has more than
 * one matching token. Eligibility and physical hit tests remain separate.
 */
export function findExactDurableRecovery(root: ParentNode | null, token: string): HTMLElement | null {
  if (!root || typeof token !== "string" || !token.trim()) return null;
  const matches=Array.from(root.querySelectorAll<HTMLElement>("[data-restore]"))
    .filter(node=>node.isConnected && node.getAttribute("data-restore")===token);
  return matches.length===1 ? matches[0] : null;
}
