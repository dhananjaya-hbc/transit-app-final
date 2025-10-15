# Vercel Deployment Instructions for Synexis Backend

## 🚀 Quick Deploy to Vercel

### Prerequisites
- Vercel account (free at [vercel.com](https://vercel.com))
- Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

---

## Option 1: Deploy via Vercel Dashboard (Easiest)

### Step 1: Prepare Your Repository

1. **Push your code to GitHub** (if not already done):
   ```bash
   cd "/Users/dhananjaya/Desktop/SLAIC073_Synexis"
   git add .
   git commit -m "Prepare for Vercel deployment"
   git push origin dhana
   ```

### Step 2: Deploy on Vercel

1. Go to [vercel.com](https://vercel.com) and sign in with GitHub
2. Click **"Add New Project"**
3. Import your GitHub repository: `Denuwan392/SLAIC073_Synexis`
4. **Configure project:**
   - **Framework Preset**: Other
   - **Root Directory**: Click "Edit" → Select `my app/SLAIC073_Synexis/backend`
   - **Build Command**: Leave empty
   - **Output Directory**: Leave empty
   - **Install Command**: `pip install -r requirements.txt`

5. **Add Environment Variable:**
   - Click "Environment Variables"
   - Add: `GEMINI_API_KEY` = `your_gemini_api_key_here`

6. Click **"Deploy"**

7. Wait 2-3 minutes for deployment

8. Get your URL: `https://your-project.vercel.app`

---

## Option 2: Deploy via Vercel CLI

### Step 1: Install Vercel CLI

```bash
npm install -g vercel
```

### Step 2: Login to Vercel

```bash
vercel login
```

### Step 3: Deploy

```bash
cd "/Users/dhananjaya/Desktop/SLAIC073_Synexis/my app/SLAIC073_Synexis/backend"
vercel
```

Follow the prompts:
- **Set up and deploy**: Yes
- **Which scope**: Your username
- **Link to existing project**: No
- **Project name**: synexis-backend
- **Directory**: ./
- **Override settings**: No

### Step 4: Add Environment Variable

```bash
vercel env add GEMINI_API_KEY
```
Paste your Gemini API key when prompted.

### Step 5: Deploy to Production

```bash
vercel --prod
```

Your backend will be live at: `https://synexis-backend.vercel.app`

---

## ⚙️ Update Mobile App

After deploying, update your mobile app to use the Vercel URL:

Edit `mobile-app-expo/src/utils/constants.ts`:

```typescript
export const API_BASE_URL = 'https://your-project.vercel.app';
```

Then rebuild your mobile app:

```bash
cd "../mobile-app-expo"
eas build --platform android --profile preview
```

---

## 🔧 Important Notes

### Vercel Limitations for Free Tier:
- ⏱️ **10-second execution timeout** (may affect complex queries)
- 📦 **250MB deployment size limit**
- 🔄 **100GB bandwidth per month**
- ⚡ **Serverless functions** (cold starts possible)

### ChromaDB Considerations:
- ⚠️ Vercel uses **ephemeral file system**
- ChromaDB data will be **rebuilt on each deployment**
- For persistent storage, consider:
  - Using Vercel Postgres/KV storage
  - Moving ChromaDB to external service (Chroma Cloud)
  - Using Pinecone or Weaviate instead

---

## 🐛 Troubleshooting

### Error: "This Serverless Function has crashed"
- Check Vercel logs in dashboard
- Ensure `GEMINI_API_KEY` is set correctly
- Verify requirements.txt has all dependencies

### Error: "Task timed out after 10 seconds"
- Gemini API calls may be slow
- Consider upgrading to Vercel Pro ($20/month for 60-second timeout)
- Or use Railway/Render for longer timeouts

### ChromaDB not working:
- Vercel's read-only file system may cause issues
- Solution: Pre-build ChromaDB index and upload as part of deployment
- Or use external vector database

---

## 🆙 Alternative: Vercel + External ChromaDB

For better performance, use **Chroma Cloud** (managed ChromaDB):

1. Sign up at [trychroma.com](https://trychroma.com)
2. Get API key and endpoint
3. Update backend to use remote ChromaDB:

```python
import chromadb
from chromadb.config import Settings

client = chromadb.HttpClient(
    host="your-chroma-instance.trychroma.com",
    port=443,
    ssl=True,
    headers={"Authorization": f"Bearer {CHROMA_API_KEY}"}
)
```

4. Add `CHROMA_API_KEY` to Vercel environment variables

---

## ✅ Deployment Checklist

- [ ] Code pushed to GitHub
- [ ] Vercel project created
- [ ] `GEMINI_API_KEY` added to Vercel environment
- [ ] Backend deployed successfully
- [ ] API endpoint tested with curl
- [ ] Mobile app updated with Vercel URL
- [ ] Mobile app rebuilt and tested

---

## 🧪 Test Your Deployment

```bash
# Test with curl
curl -X POST https://your-project.vercel.app/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "Bus from Colombo to Kandy"}'
```

Expected response:
```json
{
  "original_query": "Bus from Colombo to Kandy",
  "detected_language": "en",
  "travel_legs": ["Colombo to Kandy"],
  "final_answer": "Yes! Here are buses from Colombo to Kandy...",
  "errors": []
}
```

---

## 📊 Comparison: Vercel vs Railway

| Feature | Vercel | Railway |
|---------|--------|---------|
| Free Tier | Yes | Yes (500 hrs/month) |
| Timeout | 10s (60s Pro) | No limit |
| Storage | Ephemeral | Persistent |
| Cold Starts | Yes | Minimal |
| Best For | Stateless APIs | Stateful apps |

**Recommendation**: If ChromaDB causes issues on Vercel, use **Railway** instead (already configured in your project).

---

## 🚀 Quick Command Summary

```bash
# Deploy to Vercel via CLI
npm install -g vercel
cd "my app/SLAIC073_Synexis/backend"
vercel login
vercel
vercel env add GEMINI_API_KEY
vercel --prod

# Update mobile app
# Edit mobile-app-expo/src/utils/constants.ts with new URL
cd "../mobile-app-expo"
eas build --platform android --profile preview
```

---

**Need help?** Check [Vercel Documentation](https://vercel.com/docs) or use Railway as an alternative!
