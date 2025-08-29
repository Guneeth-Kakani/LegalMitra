const express = require('express');
const cors = require('cors');
const multer = require('multer');
const fetch = (...args) => import('node-fetch').then(({default: fetch}) => fetch(...args));
require('dotenv').config();

const app = express();
const upload = multer();
app.use(cors());
app.use(express.json());

const GEMINI_API_KEY = process.env.GEMINI_API_KEY;

// 🔍 Embedding endpoint
app.post('/embed', upload.none(), async (req, res) => {
  const { texts } = req.body;
  const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/text-embedding-004:embedContent?key=${GEMINI_API_KEY}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ contents: texts.map(text => ({ parts: [{ text }] })) }),
  });
  const data = await response.json();
  res.json(data.embeddings.map(e => e.values));
});

// 💬 Content generation endpoint
app.post('/generate', upload.none(), async (req, res) => {
  const { prompt } = req.body;
  const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro-latest:generateContent?key=${GEMINI_API_KEY}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }] }),
  });
  const data = await response.json();
  const text = data?.candidates?.[0]?.content?.parts?.[0]?.text || "No response.";
  res.json({ text });
});

app.listen(3000, () => console.log("LegalMitra backend running on port 3000"));