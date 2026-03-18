from sqlalchemy import Column, Integer, String, Boolean, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./vouchers.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class VoucherDB(Base):
    __tablename__ = "vouchers"

    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String, index=True)
    raw_text = Column(String)
    benefit = Column(String)
    rules = Column(String)
    expiry = Column(String)
    is_hot_deal = Column(Boolean, default=False)
    saved_to_wallet = Column(Boolean, default=False)

Base.metadata.create_all(bind=engine)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
