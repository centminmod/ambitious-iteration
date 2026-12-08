// Parses search queries like: shoes color:red price<100 -used
export function parseQuery(text) {
  const terms = [];
  const filters = {};
  for (const token of text.split(" ")) {
    const m = token.match(/^(\w+)([:<>])(.+)$/);
    if (m) filters[m[1]] = { op: m[2], value: m[3] };
    else if (token.startsWith("-")) terms.push({ not: token.slice(1) });
    else if (token) terms.push({ word: token });
  }
  return { terms, filters };
}
