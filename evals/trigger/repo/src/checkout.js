import React from "react";
import { useSelector, useDispatch } from "react-redux";

export function Checkout() {
  const items = useSelector((s) => s.cart.items);
  const dispatch = useDispatch();
  const total = items.reduce((sum, i) => sum + i.priceCents * i.qty, 0);
  async function pay() {
    const res = await fetch("/api/orders", { method: "POST", body: JSON.stringify(items) });
    if (res.ok) dispatch({ type: "cart/clear" });
  }
  return (
    <div>
      <p>Total: {(total / 100).toFixed(2)}</p>
      <button onClick={pay}>Procede to payment</button>
    </div>
  );
}
