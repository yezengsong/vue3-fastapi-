from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Float, DateTime, desc
from sqlalchemy.orm import relationship, DeclarativeBase



# from .database import Base

class Base(DeclarativeBase):
    pass

def my_model_dump(self,data:Base,exclude:tuple=()):
    return {c.name: getattr(self, c.name) for c in data.__table__.columns if c.name not in exclude}

class User(Base):# 所有对象表都要继承Base类
    __tablename__ = "users"#表名

    id = Column(Integer, primary_key=True)#主键字段
    uuid= Column(String, unique=True, index=True)
    name= Column(String, unique=True)
    email= Column(String, unique=True)
    avatar= Column(String)
    create_time=Column(DateTime)
    modify_time=Column(DateTime)
    items = relationship("Item", back_populates="owner")
    comments=relationship("Comment",back_populates="owner")
    @property
    def comment_count(self):
        return len(self.comments)
    @property
    def item_count(self):
        return len(self.items)

    def to_my_dict(self):
        # return my_model_dump(self,self,exclude=("items"))
        return my_model_dump(self,self) #数据字段里的relation字段不在__table__.columns里，所以不会被返回，因此不需要exclude参数

    def updateData(self,data:dict):
        for key in data:
            setattr(self,key,data[key])
        return self


class Image(Base):
    __tablename__ = "images"

    id = Column(Integer, primary_key=True)
    url = Column(String, index=True)
    name = Column(String)
    order = Column(Integer)
    img_content = Column(String)
    item_id = Column(Integer, ForeignKey("items.id"))
    item = relationship("Item", back_populates="images")
    owner_id = Column(String, ForeignKey("users.uuid"))

    def to_my_dict(self):
        # return my_model_dump(self, self, exclude=("item"))
        return my_model_dump(self, self)  # 数据字段里的relation字段不在__table__.columns里，所以不会被返回，因此不需要exclude参数

    def updateData(self, data: dict):
        for key in data:
            setattr(self, key, data[key])
        return self


    # Item的列表对象
    #关联Item表，back_populates="owner"表示在Item表中也有一个owner字段，用于关联User表，这样就可以通过User表找到Item表，也可以通过Item表找到User表
    #User表对item是一对多的关系，一个用户可以有多个item，所以在User表中有一个items字段，用于关联Item表
    #而Item表对user是多对一的关系，一个item只能属于一个用户，所以在Item表中有一个owner字段，用于关联User表，并且有ForeignKey("users.id")字段，表示外键关联User表


class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True)
    title = Column(String, index=True)
    description = Column(String, index=True)
    price=Column(Float)
    vipPrice=Column(Float)
    src= Column(String)
    type=Column(Integer,default=0)
    content= Column(String)
    star=Column(Integer)
    create_time = Column(DateTime)
    modify_time=Column(DateTime)
    owner_id = Column(String, ForeignKey("users.uuid"))#外键字段，关联users表的uuid字段
    owner = relationship("User", back_populates="items")
    images= relationship("Image", back_populates="item",order_by="Image.order")
    comments=relationship("Comment",back_populates="item")
    @property
    def comment_count(self):
        return len(self.comments)
    # 该属性不作为原始的列表字段，而是一个计算属性，返回评论的数量

    def to_my_dict(self):
        # return my_model_dump(self, self, exclude=("owner","images"))
        return my_model_dump(self, self)#数据字段里的relation字段不在__table__.columns里，所以不会被返回，因此不需要exclude参数

    def updateData(self, data: dict):
        for key in data:
            setattr(self, key, data[key])
        return self





class Comment(Base):
    __tablename__ = "comments"
    id = Column(Integer, primary_key=True)
    content= Column(String)
    order=Column(Integer)
    hint=Column(String)
    item_id = Column(Integer, ForeignKey("items.id"))
    item=relationship("Item",back_populates="comments")
    owner_id = Column(String, ForeignKey("users.uuid"))
    owner=relationship("User",back_populates="comments")
    create_time=Column(DateTime)
    images = relationship("CommentImage", back_populates="comment", order_by="CommentImage.order")
    # ========== 二级评论功能：添加与Reply表的关系，一个评论可以有多个回复 ==========
    replies = relationship("Reply", back_populates="parent_comment", order_by="Reply.create_time.asc()")
    
    def to_my_dict(self):
        return my_model_dump(self, self)

    def updateData(self, data: dict):
        for key in data:
            setattr(self, key, data[key])
        return self


# ========== 二级评论功能：新增Reply表，用于存储二级评论（回复）==========
class Reply(Base):
    """二级评论（回复）表，独立于Comment表，不破坏现有结构"""
    __tablename__ = "replies"
    id = Column(Integer, primary_key=True)
    content = Column(String)  # 回复内容
    comment_id = Column(Integer, ForeignKey("comments.id"))  # 关联的一级评论ID
    parent_comment = relationship("Comment", back_populates="replies")  # 反向关联到一级评论
    owner_id = Column(String, ForeignKey("users.uuid"))  # 回复者ID
    owner = relationship("User")  # 关联用户表
    create_time = Column(DateTime)  # 创建时间
    # ========== 二级评论功能：每个回复也可以有图片 ==========
    images = relationship("ReplyImage", back_populates="reply", order_by="ReplyImage.order")
    
    def to_my_dict(self):
        return my_model_dump(self, self)

    def updateData(self, data: dict):
        for key in data:
            setattr(self, key, data[key])
        return self


class CommentImage(Base):
    __tablename__ = "comment_images"

    id = Column(Integer, primary_key=True)
    url = Column(String, index=True)
    name = Column(String)
    order = Column(Integer)
    img_content = Column(String)
    comment_id = Column(Integer, ForeignKey("comments.id"))
    comment = relationship("Comment", back_populates="images")
    owner_id = Column(String, ForeignKey("users.uuid"))

    def to_my_dict(self):
        return my_model_dump(self, self)

    def updateData(self, data: dict):
        for key in data:
            setattr(self, key, data[key])
        return self


# ========== 二级评论功能：新增ReplyImage表，用于存储回复的图片 ==========
class ReplyImage(Base):
    """回复图片表，类似于CommentImage，但关联的是Reply表"""
    __tablename__ = "reply_images"
    
    id = Column(Integer, primary_key=True)
    url = Column(String, index=True)  # 图片URL
    name = Column(String)  # 图片名称
    order = Column(Integer)  # 排序
    img_content = Column(String)  # 图片描述
    reply_id = Column(Integer, ForeignKey("replies.id"))  # 关联的回复ID
    reply = relationship("Reply", back_populates="images")  # 关联到回复
    owner_id = Column(String, ForeignKey("users.uuid"))  # 上传者ID
    
    def to_my_dict(self):
        return my_model_dump(self, self)

    def updateData(self, data: dict):
        for key in data:
            setattr(self, key, data[key])
        return self

class Star(Base):
    __tablename__ = "stars"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, ForeignKey("users.uuid"))
    item_id = Column(Integer, ForeignKey("items.id"))
    create_time = Column(DateTime)
    
    user = relationship("User", backref="stars")
    item = relationship("Item", backref="stars")

    def to_my_dict(self):
        return my_model_dump(self, self)

    def updateData(self, data: dict):
        for key in data:
            setattr(self, key, data[key])
        return self


