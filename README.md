# FastAPI Product CRUD

A simple product management project with a web UI, JSON API, and SQLite storage.

## Run locally

```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) for the UI or
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) for Swagger API docs.
The SQLite database is created as `products.db` next to `main.py`.

## Deploy on Railway Free

1. Create an empty GitHub repository, then push this project (do not upload `venv/`):

   ```powershell
   git init
   git add .gitignore main.py static/index.html README.md requirements.txt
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
