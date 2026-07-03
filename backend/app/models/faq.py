from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Faq(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "faqs"

    question: Mapped[str] = mapped_column(String(512), nullable=False)
    answer_md: Mapped[str] = mapped_column(Text, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
