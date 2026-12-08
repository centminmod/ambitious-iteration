const { parseQuery } = require("../src/parser");

test("parses words and filters", () => {
  expect(parseQuery("shoes color:red")).toEqual({
    terms: [{ word: "shoes" }],
    filters: { color: { op: ":", value: "red" } },
  });
});
