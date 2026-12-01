from aiogram import Router
from . import start, faq, requests, contacts

main_router = Router()

main_router.include_routers(
    start.router,
    faq.router,
    requests.router,
    contacts.router
)

__all__ = ["main_router"]