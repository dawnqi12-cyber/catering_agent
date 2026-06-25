from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base


class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), default="kg")
    current_stock: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    safe_stock: Mapped[float] = mapped_column(Numeric(10, 2), default=0)

    store = relationship("Store", back_populates="inventory_items")
