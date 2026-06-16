from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
from app.schemas import PostCreate
from app.dbconnections.sqlite_db import (
    Post as SQLitePost,
    get_sqlite_session,
    create_db_and_tables
)

from app.dbconnections.postgres_db import (
    Post as PostgresPost,
    get_postgres_session,
create_postgres_db_and_tables
)
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    await create_postgres_db_and_tables()
    yield
app = FastAPI(lifespan=lifespan)

@app.post("/posts")
async def create_post(
    file: UploadFile = File(...),
    caption: str = Form(...),
    sqlite_session: AsyncSession = Depends(get_sqlite_session),
    postgres_session: AsyncSession = Depends(get_postgres_session),
):

    sqlite_post = SQLitePost(
        caption=caption,
        url="dummy_url",
        file_name=file.filename,
        file_type=file.content_type,
    )

    postgres_post = PostgresPost(
        caption=caption,
        url="dummy_url",
        file_name=file.filename,
        file_type=file.content_type,
    )

    sqlite_session.add(sqlite_post)
    postgres_session.add(postgres_post)

    await sqlite_session.commit()
    await postgres_session.commit()

    return {"message": "Saved to both SQLite and PostgreSQL"}
@app.get("/feed")
async def get_feed(
        sqlite_session: AsyncSession = Depends(get_sqlite_session)
):
    result = await sqlite_session.execute(
        select(SQLitePost).order_by(SQLitePost.created_at.desc())
    )
    posts = [row[0] for row in result.all()]

    posts_data = []
    for post in posts:
        posts_data.append({
            "id": str(post.id),
            "caption": post.caption,
            "url": post.url,
            "file_name": post.file_name,
            "created_at": post.created_at.isoformat(),
            "file_type": post.file_type
        })

    return {"posts": posts_data}













# posts = {
#     1: {
#         "title": "Introduction to Python",
#         "content": "Python is a versatile programming language known for its simplicity and readability."
#     },
#     2: {
#         "title": "Benefits of FastAPI",
#         "content": "FastAPI allows developers to build high-performance APIs with automatic documentation."
#     },
#     3: {
#         "title": "Understanding Dictionaries",
#         "content": "A dictionary in Python stores data as key-value pairs, enabling fast lookups."
#     },
#     4: {
#         "title": "Getting Started with Git",
#         "content": "Git is a distributed version control system used to track changes in source code."
#     },
#     5: {
#         "title": "REST API Basics",
#         "content": "REST APIs use HTTP methods such as GET, POST, PUT, and DELETE to manage resources."
#     }
# }
# @app.get("/posts")
# async def get_all_posts(limit: int = None):
#     if limit:
#         return list(posts.values())[:limit]
#     return posts
#
# @app.get("/posts/{post_id}")
# async def get_post(post_id: int) -> PostResponse:
#     if post_id not in posts:
#         raise HTTPException(status_code=404, detail="Post not found")
#     return posts.get(post_id)
#
# @app.post("/posts")
# async def create_post(post: PostCreate) -> PostResponse:
#    new_post =  { "title": post.title, "content": post.content}
#    posts[max(posts.keys()) + 1] = new_post
#    return new_post