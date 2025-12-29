# Jarvis Frontend (jarvis-frontend) ⚡️

A small React + Vite frontend for the Jarvis assistant used in the MoodMate project. This README explains how to get the frontend running locally, how to connect it to the backend API, and how to build and preview a production bundle.

---

## 🚀 Quick Start

Prerequisites:
- Node.js 18+ and npm (or pnpm/yarn)

Install and run the dev server:

```bash
cd jarvis-frontend
npm install
npm run dev
```

Open: http://localhost:5173

---

## 🔧 Available scripts

- `npm run dev` — start Vite dev server (HMR)
- `npm run build` — build production files into `dist/`
- `npm run preview` — locally preview the built production bundle
- `npm run lint` — run ESLint across the frontend source

(These scripts are defined in `package.json`.)

---

## 🔗 Connecting to the Backend API

The frontend currently uses an API at `http://localhost:8000` by default (see `src/JarvisApp.jsx`). To change the API URL, either:

1) Edit `src/JarvisApp.jsx` and replace the hard-coded `API_URL` value, or

2) Preferably, switch the code to use an environment variable. Example change:

```js
// src/JarvisApp.jsx
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
```

Then create a `.env` file in `jarvis-frontend/`:

```
VITE_API_URL=http://localhost:8000
```

Note: Vite exposes variables that begin with `VITE_` to the client bundle.

---

## 🧭 Project structure (key files)

- `src/main.jsx` — app entry
- `src/JarvisApp.jsx` — main Jarvis chat UI and API calls
- `src/App.jsx`, `src/App.css` — example pages/styles
- `src/index.css` — global styles
- `package.json` — scripts & dependencies

---

## 🧪 Development Tips & Troubleshooting

- If CORS issues occur while talking to the API, ensure the backend is running and CORS is enabled (`http://localhost:5173` or `*` during dev).
- To inspect streaming responses (SSE/fetch stream), check `src/JarvisApp.jsx` where the frontend reads chunks from the API.
- Run `npm run lint` to catch style problems.

---

## 📦 Building & Deploying

Build the site:

```bash
npm run build
```

Serve the built files locally for a quick check:

```bash
npm run preview
```

To deploy with the backend, copy `jarvis-frontend/dist/` into your backend static server location or configure the backend to serve the `dist` directory (FastAPI's `StaticFiles` or any static web host).

There are helper scripts at project root: `run_frontend.bat` (Windows) and `run_frontend.sh` (Unix) which automate building/serving in some setups.

---

## ✅ Notes & Next Steps

- Consider replacing the hard-coded API URL with `VITE_API_URL` as shown above for better environment separation.
- Add docs for components (`src/JarvisApp.jsx`) if you plan to extend the UI.

---

## ❤️ Contributing

Feel free to open PRs or add issues for frontend improvements.

---

If you want, I can also update `src/JarvisApp.jsx` to use `import.meta.env.VITE_API_URL` instead of the hard-coded URL — tell me if you'd like that change. 🔧
