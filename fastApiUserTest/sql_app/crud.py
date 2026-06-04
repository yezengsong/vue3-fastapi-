from datetime import datetime

from dns.e164 import query
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from . import models, schemas
from .database import SessionLocal
import os


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_user(db: Session, user_uuid: str):
    return db.query(models.User).filter(models.User.uuid == user_uuid).first()


def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_name(db: Session, name: str):
    return db.query(models.User).filter(models.User.name==name).first()

def get_user_by_fuzzy_name(db: Session, name: str):
    return db.query(models.User).filter(models.User.name.like('%name%')).all()

def get_user_by_uuid(db: Session, uuid: str):
    return db.query(models.User).filter(models.User.uuid==uuid).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email==email).first()

def update_user(db: Session, uuid: str, user: schemas.UserUpdate):
    db_user = db.query(models.User).filter(models.User.uuid == uuid).first()
    # db_user.name= user.name
    # db_user.avatar= user.avatar
    # print("db_user.to_dict()",db_user.to_dict())
    db_user.updateData(user.model_dump(exclude=("uuid","email","create_time")))
    db_user.modify_time=datetime.now()
    db.commit()
    db.refresh(db_user)
    return db_user


def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()


def create_user(db: Session, uuid:str,email:str,user: schemas.UserCreate):
    db_user = models.User(uuid=uuid,email=email,**user.model_dump())
    db_user.create_time=datetime.now()
    db_user.modify_time=datetime.now()
    print("db_user",db_user.to_my_dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    # db.refresh()方法是刷新数据库对象，使数据库对象的属性与数据库中的数据保持一致.
    return db_user



def get_items(db: Session, skip: int = 0, limit: int = 100, keyword:str='', item_type:int=0):
    # 将返回的结果按id逆序排序，如何写？order_by(models.Item.id.desc())
    if keyword and len(keyword) >= 1:
        q = '%' + keyword + '%'
        return db.query(models.Item).filter(models.Item.type==item_type).outerjoin(models.Image)\
            .outerjoin(models.User)\
            .filter(or_(models.Item.title.like(q),
                        models.Item.content.like(q),
                        models.Item.description.like(q),
                        models.Image.img_content.like(q),
                        models.User.name.like(q))).order_by(models.Item.modify_time.desc()).all()
    else:
        return db.query(models.Item).filter(models.Item.type==item_type)\
            .order_by(models.Item.modify_time.desc()).offset(skip).limit(limit).all()

def get_items_by_id(db: Session, id:int):
    return db.query(models.Item).filter(models.Item.id==id).first()

def get_items_by_uuid(db: Session, uuid:str, keyword:str='', item_type:int=0):
    if keyword and len(keyword) >= 1:
        q = '%' + keyword + '%'
        #使用outerjoin，某些关联为空也没问题，不要使用join，这样关联为空的Item被干掉了
        return db.query(models.Item).filter(models.Item.type == item_type,models.Item.owner_id == uuid)\
            .outerjoin(models.Image).outerjoin(models.Comment)\
            .filter(or_(models.Item.title.like(q),
                        models.Item.content.like(q),
                        models.Item.description.like(q),
                        models.Image.img_content.like(q),
                        models.Comment.content.like(q))).order_by(models.Item.modify_time.desc()).all()

    else:
        return db.query(models.Item).filter(models.Item.type == item_type,models.Item.owner_id == uuid)\
            .order_by(models.Item.modify_time.desc()).all()



def create_user_item(db: Session, item: schemas.ItemCreate, uuid: str):
    db_item = models.Item(**item.model_dump(), owner_id=uuid)
    db_item.star=0
    db_item.create_time=datetime.now()
    db_item.modify_time=datetime.now()
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    print("db_item",db_item.to_my_dict())
    return db_item


def modify_user_item(db: Session, item: schemas.ItemModify, item_id: int):
    db_item = db.query(models.Item).filter(models.Item.id == item_id).first()
    # db_item.update(**item.model_dump())# 非字典对象，不能使用字典对象的update方法
    # db_item.title = item.title
    # db_item.description = item.description
    # db_item.src = item.src
    # db_item.content = item.content
    # print("db_item.to_dict()",db_item.to_dict())
    db_item.updateData(item.model_dump(exclude=("owner_id","id","star"),exclude_none=True))
    db_item.modify_time=datetime.now()
    db.commit()
    db.refresh(db_item)
    return db_item


def modify_item_star(db: Session,  item_id: int, star_num:int):
    db_item = db.query(models.Item).filter(models.Item.id == item_id).first()
    # db_item.update(**item.model_dump())# 非字典对象，不能使用字典对象的update方法
    # db_item.title = item.title
    # db_item.description = item.description
    # db_item.src = item.src
    # db_item.content = item.content
    # print("db_item.to_dict()",db_item.to_dict())
    db_item.star=db_item.star+star_num
    if db_item.star<0:
        db_item.star=0
    db.commit()
    db.refresh(db_item)
    return db_item


def create_image(db: Session, image: schemas.ImageCreate, uuid: str,item_id:int):
    db_image = models.Image(**image.model_dump(), owner_id=uuid, item_id=item_id)
    db.add(db_image)
    db.commit()
    db.refresh(db_image)
    return db_image

def create_image_detail(db: Session, image: schemas.ImageModify, uuid: str,item_id:int):
    db_image = models.Image(**image.model_dump(), owner_id=uuid, item_id=item_id)
    db.add(db_image)
    db.commit()
    db.refresh(db_image)
    return db_image

def delete_item_by_id(db:Session, item_id:int):
    db_item = db.query(models.Item).filter(models.Item.id == item_id).first()
    return delete_item_by_item(db,db_item)


def delete_item_by_item(db:Session, db_item:any):
    images=db_item.images
    comments=db_item.comments
    s:str=''
    try:
        for image in images:
            delete_img_by_id(db,image.id)
        for comment in comments:
            delete_comment(db,comment.id)
        if db_item.src:
            url:str=db_item.src
            url=url[1:]
            delete_file(url)
        db.delete(db_item)
        db.commit()
        s=f"Item :{db_item.id} deleted"
    except Exception as e:
        print(e)
        s=''+e
    return s


def modify_img_by_id(db: Session, image: schemas.ImageModify, img_id: int):
    db_item = db.query(models.Image).filter(models.Image.id == img_id).first()
    db_item.updateData(image.model_dump(exclude=("owner_id","id","item_id"),exclude_none=True))
    db.commit()
    db.refresh(db_item)
    return db_item

def delete_img_by_id(db: Session, img_id: int):
    db_item = db.query(models.Image).filter(models.Image.id == img_id).first()
    url:str=db_item.url
    url=url[1:]
    # 注意，url头部有一个斜杠，需要去掉，不去掉，路径不同，删除失败

    delete_file(url)
    db.delete(db_item)
    db.commit()
    return db_item

def delete_img_by_path(filepath: str):
    url="images/"+filepath
    if filepath=='logo.png':# 不删除该文件
        return {"ack":filepath}
    s=delete_file(url)
    return {"ack":s}



def delete_file(filename):
    if os.path.exists(filename):
        os.remove(filename)
        s=f"文件 {filename} 删除成功！"
        print(s)
        return s
    else:
        s=f"文件 {filename} 不存在。"
        print(s)
        return s


def get_images_by_item(db: Session, item_id: int):
    return db.query(models.Image).filter(models.Image.item_id == item_id).all()



def get_image(db: Session, id: int):
    return db.query(models.Image).filter(models.Image.id == id).first()



def create_comment(db: Session, item_id:int, uuid: str,comment:schemas.CommentCreate):
    comment_data = comment.model_dump()
    
    db_item = models.Comment(**comment_data, item_id=item_id, owner_id=uuid)
    db_item.create_time=datetime.now()
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    print("db_comment",db_item.to_my_dict())
    return db_item


def delete_comment(db: Session, id:int):
    db_item = db.query(models.Comment).filter(models.Comment.id == id).first()
    db.delete(db_item)
    db.commit()
    return db_item


def get_comment_byid(db: Session, id:int):
    db_item = db.query(models.Comment).filter(models.Comment.id == id).first()
    return db_item

def get_comment_by_ownerId(db: Session, uuid:str, keyword:str = ''):
    query = db.query(models.Comment).filter(models.Comment.owner_id == uuid)
    if keyword and len(keyword) >= 1:
        q = f"%{keyword}%"
        query = query.filter(models.Comment.content.like(q))
    return query.order_by(models.Comment.create_time.desc()).all()

def get_comment_by_itemId(db:Session,item_id:int):
    # 查询一级评论，使用joinedload预加载关联数据以避免懒加载问题
    comments = db.query(models.Comment).filter(
        models.Comment.item_id==item_id
    ).options(
        joinedload(models.Comment.owner),  # 预加载评论所有者
        joinedload(models.Comment.images),  # 预加载评论图片
        joinedload(models.Comment.item)  # 预加载关联的文章
    ).order_by(models.Comment.create_time.desc()).all()
    
    result = []
    for comment in comments:
        comment_dict = comment.to_my_dict()
        comment_dict['owner'] = comment.owner.to_my_dict() if comment.owner else None
        
        # ========== 确保图片数据被正确加载 ==========
        comment_dict['images'] = [img.to_my_dict() for img in comment.images] if comment.images else []
        
        # ========== 二级评论功能：获取该评论下的所有回复 ==========
        replies = db.query(models.Reply).filter(
            models.Reply.comment_id == comment.id
        ).options(
            joinedload(models.Reply.owner),  # 预加载回复所有者
            joinedload(models.Reply.images)  # 预加载回复图片
        ).order_by(models.Reply.create_time.asc()).all()
        
        reply_list = []
        for reply in replies:
            reply_dict = reply.to_my_dict()
            reply_dict['owner'] = reply.owner.to_my_dict() if reply.owner else None
            # ========== 二级评论功能：添加回复的图片列表 ==========
            reply_dict['images'] = [img.to_my_dict() for img in reply.images] if reply.images else []
            reply_list.append(reply_dict)
        
        comment_dict['replies'] = reply_list
        comment_dict['reply_count'] = len(reply_list)
        
        # ========== 修复：添加item字段，CommentDetail需要这个字段 ==========
        if comment.item:
            comment_dict['item'] = comment.item.to_my_dict()
        else:
            comment_dict['item'] = None
        
        result.append(comment_dict)
    
    return result


# ========== 评论图片相关CRUD函数 ==========

def create_comment_image(db: Session, image: schemas.CommentImageCreate, uuid: str, comment_id: int):
    """创建评论图片"""
    db_image = models.CommentImage(**image.model_dump(), owner_id=uuid, comment_id=comment_id)
    db.add(db_image)
    db.commit()
    db.refresh(db_image)
    return db_image


def get_comment_image(db: Session, id: int):
    """获取评论图片"""
    return db.query(models.CommentImage).filter(models.CommentImage.id == id).first()


def modify_comment_image_by_id(db: Session, image: schemas.CommentImageModify, img_id: int):
    """修改评论图片"""
    db_item = db.query(models.CommentImage).filter(models.CommentImage.id == img_id).first()
    if db_item:
        db_item.updateData(image.model_dump(exclude=("owner_id", "id", "comment_id"), exclude_none=True))
        db.commit()
        db.refresh(db_item)
    return db_item


def delete_comment_image_by_id(db: Session, img_id: int):
    """删除评论图片"""
    db_item = db.query(models.CommentImage).filter(models.CommentImage.id == img_id).first()
    if db_item:
        url = db_item.url
        if url and url.startswith('/'):
            url = url[1:]
            delete_file(url)
        db.delete(db_item)
        db.commit()
    return db_item


# ========== 二级评论功能：添加Reply相关的CRUD函数 ==========

def create_reply(db: Session, comment_id: int, uuid: str, reply: schemas.ReplyCreate):
    """创建二级评论（回复）"""
    reply_data = reply.model_dump()
    
    db_reply = models.Reply(**reply_data, comment_id=comment_id, owner_id=uuid)
    db_reply.create_time = datetime.now()
    db.add(db_reply)
    db.commit()
    db.refresh(db_reply)
    print("db_reply", db_reply.to_my_dict())
    return db_reply


def get_reply_byid(db: Session, id: int):
    """根据ID获取回复"""
    return db.query(models.Reply).filter(models.Reply.id == id).first()


def delete_reply(db: Session, id: int):
    """删除回复"""
    db_reply = db.query(models.Reply).filter(models.Reply.id == id).first()
    if db_reply:
        db.delete(db_reply)
        db.commit()
    return db_reply


def create_reply_image(db: Session, image: schemas.ReplyImageCreate, uuid: str, reply_id: int):
    """创建回复图片"""
    db_image = models.ReplyImage(**image.model_dump(), owner_id=uuid, reply_id=reply_id)
    db.add(db_image)
    db.commit()
    db.refresh(db_image)
    return db_image


def modify_reply_image_by_id(db: Session, image: schemas.ReplyImageModify, img_id: int):
    """修改回复图片"""
    db_item = db.query(models.ReplyImage).filter(models.ReplyImage.id == img_id).first()
    if db_item:
        db_item.updateData(image.model_dump(exclude=("owner_id", "id", "reply_id"), exclude_none=True))
        db.commit()
        db.refresh(db_item)
    return db_item


def delete_reply_image_by_id(db: Session, img_id: int):
    """删除回复图片"""
    db_item = db.query(models.ReplyImage).filter(models.ReplyImage.id == img_id).first()
    if db_item:
        url = db_item.url
        if url and url.startswith('/'):
            url = url[1:]
            delete_file(url)
        db.delete(db_item)
        db.commit()
    return db_item


def get_reply_image(db: Session, id: int):
    """获取回复图片"""
    return db.query(models.ReplyImage).filter(models.ReplyImage.id == id).first()

def toggle_star(db: Session, user_uuid: str, item_id: int):
    existing_star = db.query(models.Star).filter(
        models.Star.user_id == user_uuid,
        models.Star.item_id == item_id
    ).first()
    
    if existing_star:
        db.delete(existing_star)
        db.commit()
        db_item = db.query(models.Item).filter(models.Item.id == item_id).first()
        if db_item:
            db_item.star = max(0, db_item.star - 1)
            db.commit()
            db.refresh(db_item)
        return {"action": "unstarred", "starred": False, "star_count": db_item.star if db_item else 0}
    else:
        new_star = models.Star(user_id=user_uuid, item_id=item_id, create_time=datetime.now())
        db.add(new_star)
        db.commit()
        
        db_item = db.query(models.Item).filter(models.Item.id == item_id).first()
        if db_item:
            db_item.star += 1
            db.commit()
            db.refresh(db_item)
        
        return {"action": "starred", "starred": True, "star_count": db_item.star if db_item else 0}


def get_user_stars(db: Session, user_uuid: str, skip: int = 0, limit: int = 100):
    return db.query(models.Star).filter(models.Star.user_id == user_uuid).offset(skip).limit(limit).all()


def get_item_stars(db: Session, item_id: int):
    return db.query(models.Star).filter(models.Star.item_id == item_id).all()


def is_user_starred_item(db: Session, user_uuid: str, item_id: int):
    return db.query(models.Star).filter(
        models.Star.user_id == user_uuid,
        models.Star.item_id == item_id
    ).first() is not None

