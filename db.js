// Thin wrapper around Firebase Auth + Firestore, shaped like the old artifact `db`:
//   db.collection(path).add(data) / .onSnapshot(cb, onError)
//   db.doc(path).set(data) / .update(data) / .delete()
// The app script waits for window.RB (event 'rb-ready').
//
// Local testing without Firebase: open http://localhost:<port>/?demo
// (stores everything in this browser's localStorage only).
import { firebaseConfig, recipeProxy } from './firebase-config.js';
window.RECIPE_PROXY = window.RECIPE_PROXY || recipeProxy || '';

const FB = 'https://www.gstatic.com/firebasejs/10.12.2/';
const configured = !!(firebaseConfig && firebaseConfig.apiKey && !/PASTE/.test(firebaseConfig.apiKey));
const demo = /[?&]demo\b/.test(location.search) && /^(localhost|127\.0\.0\.1)$/.test(location.hostname);

function done(rb) { window.RB = rb; dispatchEvent(new Event('rb-ready')); }

if (demo) done(demoBackend());
else if (!configured) done({ configured: false });
else {
  try {
    const [{ initializeApp }, A, F] = await Promise.all([
      import(FB + 'firebase-app.js'),
      import(FB + 'firebase-auth.js'),
      import(FB + 'firebase-firestore.js'),
    ]);
    const app = initializeApp(firebaseConfig);
    const auth = A.getAuth(app);
    A.getRedirectResult(auth).catch(() => {});
    let fs;
    try {
      fs = F.initializeFirestore(app, {
        ignoreUndefinedProperties: true,
        localCache: F.persistentLocalCache({ tabManager: F.persistentMultipleTabManager() }),
      });
    } catch (e) {
      fs = F.initializeFirestore(app, { ignoreUndefinedProperties: true });
    }
    const db = {
      collection: p => ({
        add: d => F.addDoc(F.collection(fs, p), d),
        onSnapshot: (cb, er) => F.onSnapshot(F.collection(fs, p), cb, er),
      }),
      doc: p => ({
        set: d => F.setDoc(F.doc(fs, p), d),
        update: d => F.updateDoc(F.doc(fs, p), d),
        delete: () => F.deleteDoc(F.doc(fs, p)),
      }),
    };
    done({
      configured: true,
      db,
      onUser: cb => A.onAuthStateChanged(auth, cb),
      async signIn() {
        const p = new A.GoogleAuthProvider();
        p.setCustomParameters({ prompt: 'select_account' });
        try { await A.signInWithPopup(auth, p); }
        catch (e) {
          if (/popup-blocked|operation-not-supported/.test(e.code || '')) await A.signInWithRedirect(auth, p);
          else throw e;
        }
      },
      signOut: () => A.signOut(auth),
      // long-lived sign-in token for the Apple Watch shortcuts (see WATCH.md)
      token: () => (auth.currentUser && auth.currentUser.refreshToken) || null,
    });
  } catch (e) {
    console.error(e);
    done({ configured: true, failed: true });
  }
}

// In-memory + localStorage stand-in with the same surface, for local testing only.
function demoBackend() {
  const KEY = 'rbdemo';
  let store = {};
  try { store = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) {}
  const subs = [];
  const parent = p => p.split('/').slice(0, -1).join('/');
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} };
  const snap = c => ({ docs: Object.keys(store).filter(k => parent(k) === c).map(k => ({ id: k.split('/').pop(), data: () => structuredClone(store[k]) })) });
  const fire = c => { save(); subs.filter(s => s.c === c).forEach(s => setTimeout(() => s.cb(snap(c)), 0)); };
  const clean = d => JSON.parse(JSON.stringify(d));
  const db = {
    collection: c => ({
      add: async d => { const id = Math.random().toString(36).slice(2, 12); store[c + '/' + id] = clean(d); fire(c); return { id }; },
      onSnapshot: cb => { subs.push({ c, cb }); setTimeout(() => cb(snap(c)), 0); return () => {}; },
    }),
    doc: p => ({
      set: async d => { store[p] = clean(d); fire(parent(p)); },
      update: async d => { if (!store[p]) throw new Error('No document to update'); Object.assign(store[p], clean(d)); fire(parent(p)); },
      delete: async () => { delete store[p]; fire(parent(p)); },
    }),
  };
  return {
    configured: true, db,
    onUser: cb => setTimeout(() => cb({ uid: 'demo', email: 'demo@localhost' }), 0),
    signIn: async () => {}, signOut: async () => { localStorage.removeItem(KEY); },
    token: () => 'demo-access-code',
  };
}
