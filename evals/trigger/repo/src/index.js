import React from "react";
import { createRoot } from "react-dom/client";
import { Provider } from "react-redux";
import { store } from "./store";
import { Checkout } from "./checkout";
import { restoreSession } from "./resume";

restoreSession(store).then(() => {
  createRoot(document.getElementById("root")).render(
    <Provider store={store}><Checkout /></Provider>
  );
});
