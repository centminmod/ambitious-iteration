import { createStore, applyMiddleware, combineReducers } from "redux";
import { thunk } from "redux-thunk";

function cart(state = { items: [] }, action) {
  switch (action.type) {
    case "cart/add":
      return { items: [...state.items, action.item] };
    case "cart/clear":
      return { items: [] };
    default:
      return state;
  }
}

function session(state = { user: null, restored: false }, action) {
  return action.type === "session/restored" ? { ...action.session, restored: true } : state;
}

export const store = createStore(combineReducers({ cart, session }), applyMiddleware(thunk));
