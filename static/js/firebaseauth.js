// Import the functions you need from the SDKs you need
import { initializeApp } from "https://www.gstatic.com/firebasejs/12.5.0/firebase-app.js";
import { getAnalytics } from "https://www.gstatic.com/firebasejs/12.5.0/firebase-analytics.js";
import { getAuth, createUserWithEmailAndPassword, signInWithEmailAndPassword, sendPasswordResetEmail, signInWithPopup, GoogleAuthProvider, onAuthStateChanged } from "https://www.gstatic.com/firebasejs/12.5.0/firebase-auth.js";

// Your web app's Firebase configuration
const firebaseConfig = {
  apiKey: "AIzaSyBBVre2i_oEr32FNoFO90GW2X9ns57IXvs",
  authDomain: "linguago-88281.firebaseapp.com",
  projectId: "linguago-88281",
  storageBucket: "linguago-88281.firebasestorage.app",
  messagingSenderId: "504440131311",
  appId: "1:504440131311:web:62401cd1c735794c97551a",
  measurementId: "G-CBE7MT3N3Z"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);
const analytics = getAnalytics(app);
const auth = getAuth(app);
const googleProvider = new GoogleAuthProvider();

// Export Firebase auth for use in other scripts
window.firebaseAuth = auth;
window.firebaseGoogleProvider = googleProvider;

