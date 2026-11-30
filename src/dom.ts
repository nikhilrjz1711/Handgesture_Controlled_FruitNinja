/** Looks up a required element and checks its type, failing loudly if the markup is wrong. */
export function byId<T extends HTMLElement>(id: string, type: new () => T): T {
  const el = document.getElementById(id);
  if (!(el instanceof type)) {
    throw new Error(`Missing or unexpected element #${id}`);
  }
  return el;
}
