// RFC 4122 v4 UUID without a remote jslib import, so the tests run offline.
// Each sale needs a fresh client_id: the API is idempotent on it.
export function uuidv4() {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
    const r = (Math.random() * 16) | 0;
    return (c === 'x' ? r : (r & 0x3) | 0x8).toString(16);
  });
}
