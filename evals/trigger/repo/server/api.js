const express = require("express");
const products = require("../products.json");

const app = express();
app.get("/api/products/:id", (req, res) => {
  res.json(products.find((p) => p.sku === req.params.id) || null);
});
app.post("/api/orders", express.json(), (req, res) => res.status(201).json({ ok: true }));
app.listen(3000);
