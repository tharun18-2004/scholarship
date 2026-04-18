# Scholarship Chat Frontend

This is a separate Next.js frontend scaffold for a more modern chat-style UI than Streamlit can comfortably provide.

## Install

Based on the current Next.js App Router docs, create/install with Node.js 20.9+.

```bash
npm install
npm run dev
```

Open `http://localhost:3000`.

## Current state

- Modern chat layout is implemented
- Uses mock data in `lib/mock-data.ts`
- Ready to connect to a Python backend API for:
  - scholarship matching
  - student chatbot replies
  - tracker operations

## Suggested next step

Expose the current Python logic through API endpoints, then replace the mock data and local message handler in `app/page.tsx` with real fetch calls.
