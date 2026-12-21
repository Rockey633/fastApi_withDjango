# FastAPI Product CRUD

A simple product management project with a web UI and JSON API. It uses SQLite locally and PostgreSQL when `DATABASE_URL` is set.

## Run locally

```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) for the UI or
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) for Swagger API docs.
The local SQLite database is created as `products.db` next to `main.py`.

## Deploy on Vercel

Vercel Functions have a read-only filesystem, so use a hosted PostgreSQL database
for deployed product data. Create a database through the Vercel Marketplace or
with a PostgreSQL provider such as Neon, then copy its pooled connection string.

1. Push the project to GitHub. From PowerShell:

   ```powershell
   git init
   git add .gitignore main.py static/index.html README.md requirements.txt vercel.json
   git commit -m "Deploy FastAPI product CRUD"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
   git push -u origin main
   ```

2. In Vercel, choose **Add New → Project** and import the repository. Vercel
   detects the FastAPI app from `main.py` and `requirements.txt`.
3. Before clicking **Deploy**, add `DATABASE_URL` in the project environment
   variables and paste the PostgreSQL connection string. Select Production (and
   Preview/Development if needed). If the project is already deployed, add the
   variable in **Project Settings → Environment Variables** and redeploy.
4. Click **Deploy**, then open the Vercel `.vercel.app` URL for the UI. API
   documentation is at `/docs`.

`vercel.json` includes the `static/` UI file in the Python Function bundle.
Keep the database URL private and do not commit it to GitHub. Database provider
free-tier limits are separate from Vercel's Hobby plan.

## Deploy on Railway Free

1. Create an empty GitHub repository, then push this project (do not upload `venv/`):

   ```powershell
   git init
   git add .gitignore main.py static/index.html README.md requirements.txt vercel.json
   git commit -m "Deploy FastAPI product CRUD"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
   git push -u origin main
   ```

2. In Railway, create a project using **Deploy from GitHub repo** and select the repository.
3. In the service settings, set the start command to:

   ```sh
   uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

4. Add a Volume to the service and set its mount path to `/data`. Railway provides
   `RAILWAY_VOLUME_MOUNT_PATH`; the app stores `products.db` in that directory so
   product data survives redeploys.
5. In **Networking**, generate a Railway domain and open it to view the UI.
   Swagger docs are available at `/docs`.

Railway's Free plan currently includes $5 of monthly usage credit. Services sleep
after a period without outbound traffic and wake when a request arrives. Keep an
eye on the usage page; usage beyond included credits may incur charges.

## Routes

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Product CRUD UI |
| `POST` | `/products/` | Create a product |
| `GET` | `/products/` | List products |
| `GET` | `/products/{product_id}` | Get one product |
| `PUT` | `/products/{product_id}` | Replace a product |
| `DELETE` | `/products/{product_id}` | Delete a product |
