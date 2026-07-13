from app.database import Base
from sqlalchemy import Column,String,Integer,Boolean,ForeignKey,UniqueConstraint
from sqlalchemy.orm import relationship,validates
from sqlalchemy.sql.sqltypes import TIMESTAMP
from sqlalchemy.sql.expression import text
import secrets




class User(Base):
    __tablename__="users"
    id= Column(Integer,primary_key=True,nullable=False)
    username = Column(String,nullable=False,unique=True)
    email = Column(String,unique=True,nullable=False)
    password = Column(String,nullable=False)
    is_active = Column(Boolean,server_default='FALSE')
    is_admin = Column(Boolean,nullable=False,server_default='FALSE')
    created_at = Column(TIMESTAMP(timezone=True),server_default=(text('now()')))
    is_superadmin = Column(Boolean,server_default='FALSE')
    must_change_password = Column(Boolean,server_default='FALSE')


class OTP(Base):
    __tablename__="code"
    id = Column(Integer,primary_key=True)
    email = Column(String,ForeignKey("users.email",ondelete="CASCADE"))
    code = Column(Integer,nullable=False)
    created_at = Column(TIMESTAMP(timezone=True),server_default=(text('now()')))
    expires_at = Column(TIMESTAMP(timezone=True))


class Book(Base):
    __tablename__= "books"
    id = Column(String(50),primary_key=True)
    title = Column(String(100),nullable=False,index=True)
    description = Column(String(255),nullable=True)
    category = Column(String,nullable=False,index=True)
    total_pages = Column(Integer,nullable=False)
    created_by = Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),nullable=False)
    created_at = Column(TIMESTAMP(timezone=True),server_default=text('now()'))
    creator = relationship("User")
    __table_args__ = (
        UniqueConstraint('title', 'category', name='_title_category_uc'),
    )



class Progress(Base):
    __tablename__="users_progress"
    user_id=Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),primary_key=True)
    book_id = Column(String(50),ForeignKey("books.id",ondelete="CASCADE"),primary_key=True)
    current_page = Column(Integer,default=0,nullable=False)
    status = Column(String,nullable=False)
    book = relationship("Book")




