/**
 * Helpers for sanitizing AI agent Markdown responses and safely formatting dates
 * across both Storytelling Mode and Classic Dashboard.
 */

export function sanitizeAgentMarkdown(raw?: string): string {
  if (!raw) return "";
  let text = raw.trim();

  // Strip leaked Python list/dict tool outputs prepended by the agent framework
  // e.g. [{'flight_number': 'DEL101', ...}][{...}]**Heading**
  while (/^\[\s*\{[\s\S]*?\}\s*\]/.test(text)) {
    const next = text.replace(/^\[\s*\{[\s\S]*?\}\s*\]\s*/, "");
    if (next === text) break;
    text = next;
  }

  // Strip leading bare Kayak / Booking URLs glued directly onto headings/text
  text = text.replace(/^(?:https?:\/\/[^\s*#]+)+(?=\*\*|#|[A-Z])/i, "").trimStart();

  // Convert literal <br> tags safely without enabling raw HTML rendering
  text = text
    .split("\n")
    .map((line) => {
      const trimmed = line.trim();
      if (trimmed.startsWith("|") && trimmed.endsWith("|")) {
        return line.replace(/<br\s*\/?>/gi, " • ");
      }
      return line.replace(/<br\s*\/?>/gi, "\n");
    })
    .join("\n");

  // Clean stray trailing markdown divider or orphan heading markers
  text = text.replace(/(\s*---\s*|\s*##\s*[^\n]*$)+$/g, "").trim();

  return text;
}

export function formatDayDate(
  dateStr?: string,
  options?: Intl.DateTimeFormatOptions
): string | null {
  if (!dateStr) return null;
  const cleaned = dateStr.replace(/\u202f/g, " ").trim();
  if (!cleaned) return null;

  // Reject partial strings like "Thursday 12" that JS parses as year 2001 or Invalid Date
  const hasFullDate =
    /\d{4}-\d{2}-\d{2}/.test(cleaned) ||
    /\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b/i.test(cleaned) ||
    /\b\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*,?\s+\d{4}\b/i.test(cleaned);

  if (!hasFullDate) {
    return cleaned;
  }

  const parsed = new Date(cleaned);
  if (Number.isNaN(parsed.getTime()) || parsed.getFullYear() < 2020) {
    return cleaned;
  }

  return parsed.toLocaleDateString(
    undefined,
    options || {
      weekday: "short",
      month: "short",
      day: "numeric",
      year: "numeric",
    }
  );
}
