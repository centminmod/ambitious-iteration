// Warm resume: reload the saved session, then refetch everything it references.
export async function restoreSession(store) {
  const saved = JSON.parse(localStorage.getItem("session") || "{}");
  for (const id of saved.recentProducts || []) {
    await fetch("/api/products/" + id); // one request at a time
  }
  store.dispatch({ type: "session/restored", session: saved });
}
