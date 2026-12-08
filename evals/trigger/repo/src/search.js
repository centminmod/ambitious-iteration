import { parseQuery } from "./parser";

export function search(products, text) {
  const { terms } = parseQuery(text);
  return products.filter((p) =>
    terms.every((t) => (t.word ? p.title.includes(t.word) : !p.title.includes(t.not)))
  );
}
