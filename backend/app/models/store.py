from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base


class Store(Base):
    __tablename__ = "stores"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    city: Mapped[str] = mapped_column(String(50), default="")
    business_type: Mapped[str] = mapped_column(String(50), default="quick_service")

    menu_items = relationship("MenuItem", back_populates="store")
    inventory_items = relationship("InventoryItem", back_populates="store")
    orders = relationship("Order", back_populates="store")
