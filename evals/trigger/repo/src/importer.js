// Nightly supplier feed import. The feed is now about 2 GB.
const fs = require("fs");

function importFeed(path) {
  const rows = fs.readFileSync(path, "utf8").split("\n");
  const products = [];
  for (const row of rows) {
    const [sku, title, price] = row.split(",");
    if (!products.find((p) => p.sku === sku)) products.push({ sku, title, price: Number(price) });
  }
  fs.writeFileSync("products.json", JSON.stringify(products));
}

importFeed(process.argv[2]);
