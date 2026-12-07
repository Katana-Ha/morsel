// Web app config from the Firebase console (Project settings → Your apps).
// These values are not secret. Who can read or write data is controlled by the Firestore rules.
export const firebaseConfig = {
  apiKey: "AIzaSyAL8q6zsXIHjBFjcCW4Tg2YIIWYtMapOKw",
  authDomain: "recipefoodlogginggroceriesapp.firebaseapp.com",
  projectId: "recipefoodlogginggroceriesapp",
  storageBucket: "recipefoodlogginggroceriesapp.firebasestorage.app",
  messagingSenderId: "282313476145",
  appId: "1:282313476145:web:d37241b9890c7970176d10"
};

// Address of the Cloudflare Worker that fetches recipe pages (worker/recipe-fetch.js).
// Leave empty until it's set up; "From a website" then asks for the page source instead.
export const recipeProxy = "https://morsel-fetch.charleshbarter.workers.dev/";
