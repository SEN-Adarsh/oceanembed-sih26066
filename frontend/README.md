# OceanEmbed Frontend

Next.js + TypeScript product frontend for Vercel.

## Local Run

```powershell
npm install
$env:NEXT_PUBLIC_API_URL = "http://127.0.0.1:8000"
npm run dev
```

The Vercel project root should be `frontend/`. Configure `NEXT_PUBLIC_API_URL` to the deployed FastAPI service URL.

The frontend never bundles PyTorch, model checkpoints, or the large NetCDF product. It consumes compact API responses and explicit historical/operational status metadata.
