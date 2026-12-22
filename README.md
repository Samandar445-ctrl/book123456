# Book Neighbor backend

Needs Python 3.10+ and PostgreSQL.

    createdb books
    pip install -r requirements.txt
    export DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/books
    uvicorn main:app --reload

Open http://localhost:8000/docs to try the API. Tables are created on startup.

No login yet: anyone can edit any book. Add authentication before putting it online.
