"""Minimal FastAPI application for admin dashboard only."""

from fastapi import FastAPI

from app.api.v1 import admin_router

app = FastAPI(title="EmberBuild Admin Only")

app.include_router(admin_router.router)
