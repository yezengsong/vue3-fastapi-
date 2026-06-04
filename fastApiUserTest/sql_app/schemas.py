import datetime

from pydantic import BaseModel
from sqlalchemy import DateTime



class ImageUploadAck(BaseModel):
    src:str

class DeleteAck(BaseModel):
    ack:str


class ImageBase(BaseModel):
    name:str=""
    url:str=""




class ImageCreate(ImageBase):
    pass


class ImageModify(ImageBase):
    img_content:str|None=None
    order:int|None=None


class ImageSimple(ImageModify):
    id:int




class Image(ImageBase):
    id:int
    item_id:int
    owner_id:str
    class Config:
        from_attributes=True

class ImageDetail(Image):
    img_content:str|None=None
    order:int|None=None



class CommentImageBase(BaseModel):
    name:str=""
    url:str=""


class CommentImageCreate(CommentImageBase):
    pass


class CommentImageModify(CommentImageBase):
    img_content:str|None=None
    order:int|None=None


class CommentImageSimple(CommentImageModify):
    id:int


class CommentImage(CommentImageBase):
    id:int
    comment_id:int
    owner_id:str
    
    class Config:
        from_attributes=True


class CommentImageDetail(CommentImage):
    img_content:str|None=None
    order:int|None=None


class ItemBase(BaseModel):
    title: str|None=None
    description: str | None = None
    src:str|None=None
    price:float|None=None
    type:int|None=None
    vipPrice:float|None=None
    content: str | None = None



class ItemCreate(ItemBase):#创建数据是不知道id和owner_id的，所以不需要id和owner_id
    pass

class ItemModify(ItemBase):
    pass


class UserItem(BaseModel):
    name:str

class UserBase(UserItem):
    avatar: str | None = None




class Item(ItemBase):
    id: int
    owner_id: str
    star: int=0
    modify_time:datetime.datetime
    create_time:datetime.datetime
    owner:UserBase
    comment_count:int=0
    class Config:
        from_attributes = True





class UserUpdate(UserBase):
    pass


class UserCreate(UserBase):#创建用户是不知道id和items的，所以不需要id和items
    pass


class User(UserBase):#读用户数据
    id: int
    uuid: str
    class Config:
        from_attributes = True
    # Pydantic's orm_mode will tell the Pydantic model to read the data even if it is not a dict,
    # but an ORM model (or any other arbitrary object with attributes). like
    # user.id


class CommentBase(BaseModel):
    content:str
    order:int
    hint:str


class CommentCreate(CommentBase):
    pass


class CommentShow(CommentCreate):

    id:int
    create_time:datetime.datetime
    owner_id: str
    owner: UserBase
    # ========== 添加评论图片字段 ==========
    images: list[CommentImageSimple] = []
    # ========== 二级评论功能：在一级评论中添加回复列表和回复数量（使用前向引用）==========
    replies: list['ReplyShow'] = []
    reply_count: int = 0
    class Config:
        from_attributes = True


class CommentDetail(CommentShow):
    item_id:int
    item: ItemBase


# ========== 二级评论功能：添加Reply相关的Schema（放在UserBase和ItemBase之后）==========

class ReplyBase(BaseModel):
    """回复的基础Schema"""
    content: str


class ReplyCreate(ReplyBase):
    """创建回复的Schema"""
    pass


class ReplyImageBase(BaseModel):
    """回复图片的基础Schema"""
    name: str = ""
    url: str = ""


class ReplyImageCreate(ReplyImageBase):
    """创建回复图片的Schema"""
    pass


class ReplyImageModify(ReplyImageBase):
    """修改回复图片的Schema"""
    img_content: str | None = None
    order: int | None = None


class ReplyImageSimple(ReplyImageModify):
    """回复图片的简单展示Schema"""
    id: int


class ReplyShow(ReplyBase):
    """回复的展示Schema"""
    id: int
    create_time: datetime.datetime
    owner_id: str
    owner: UserBase
    images: list[ReplyImageSimple] = []
    
    class Config:
        from_attributes = True


# ========== 二级评论功能：前向引用解决循环依赖问题 ==========
CommentShow.model_rebuild()

class UserDetail(User):#读用户数据
    items: list[Item] = []
    comments:list[CommentShow]=[]
    item_count:int=0
    comment_count:int=0
    class Config:
        from_attributes = True


class UserProfile(UserDetail):#读取"我的"页面的用户数据
    email:str
    class Config:
        from_attributes = True


class UserSimpleProfile(User):  # 读取用户简略数据，除去items和comments列表
    email: str
    item_count:int=0
    comment_count:int=0
    class Config:
        from_attributes = True


class ItemDetail(Item):
    content: str|None=None
    images: list[ImageSimple] = []
    comments:list[CommentShow]=[]
    class Config:
        from_attributes = True


class StarBase(BaseModel):
    user_id: str
    item_id: int


class StarCreate(StarBase):
    pass


class Star(StarBase):
    id: int
    create_time: datetime.datetime
    
    class Config:
        from_attributes = True


class StarToggleResponse(BaseModel):
    action: str
    starred: bool
    star_count: int
    
    class Config:
        from_attributes = True
