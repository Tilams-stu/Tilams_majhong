// Paste this into the Mahjong Soul DevTools Console.
// It only searches the current browser page storage and prints candidates.
// Nothing is uploaded. Full values are saved in window.__majsoulTokenCandidates.
(async function searchMajsoulToken() {
  const keywordRe = /token|access|auth|login|account|credential|session/i;
  const candidates = [];

  function preview(value) {
    const text = String(value);
    if (text.length <= 16) return text;
    return `${text.slice(0, 8)}...${text.slice(-6)}`;
  }

  function add(where, key, value) {
    if (value == null) return;
    let text;
    try {
      text = typeof value === "string" ? value : JSON.stringify(value);
    } catch (_) {
      text = String(value);
    }
    if (!text || text.length < 12) return;
    if (keywordRe.test(key) || keywordRe.test(text)) {
      candidates.push({ where, key, value: text });
    }
  }

  for (const storageName of ["localStorage", "sessionStorage"]) {
    const storage = window[storageName];
    for (let i = 0; i < storage.length; i += 1) {
      const key = storage.key(i);
      add(storageName, key, storage.getItem(key));
    }
  }

  if (indexedDB.databases) {
    const dbs = await indexedDB.databases();
    for (const dbInfo of dbs) {
      if (!dbInfo.name) continue;
      await new Promise((resolve) => {
        const req = indexedDB.open(dbInfo.name);
        req.onerror = () => resolve();
        req.onsuccess = () => {
          const db = req.result;
          const stores = Array.from(db.objectStoreNames);
          if (!stores.length) {
            db.close();
            resolve();
            return;
          }
          let pending = stores.length;
          for (const storeName of stores) {
            try {
              const tx = db.transaction(storeName, "readonly");
              const store = tx.objectStore(storeName);
              const getReq = store.getAll(undefined, 50);
              getReq.onsuccess = () => {
                for (const item of getReq.result || []) {
                  add(`indexedDB:${dbInfo.name}/${storeName}`, storeName, item);
                }
              };
              tx.oncomplete = tx.onerror = tx.onabort = () => {
                pending -= 1;
                if (pending === 0) {
                  db.close();
                  resolve();
                }
              };
            } catch (_) {
              pending -= 1;
              if (pending === 0) {
                db.close();
                resolve();
              }
            }
          }
        };
      });
    }
  }

  window.__majsoulTokenCandidates = candidates;
  console.table(
    candidates.map((item, index) => ({
      index,
      where: item.where,
      key: item.key,
      length: item.value.length,
      preview: preview(item.value),
    })),
  );
  console.log("Full values are in window.__majsoulTokenCandidates.");
  console.log("Copy one locally with: copy(window.__majsoulTokenCandidates[INDEX].value)");
})();

