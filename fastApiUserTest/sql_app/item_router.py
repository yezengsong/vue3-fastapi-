import mimetypes
import os
import time
import uuid

from fastapi import APIRouter, Depends, UploadFile, HTTPException, Response, File
from sqlalchemy.orm import Session

from auth.db import User
from auth.users import current_active_user
from sql_app import schemas, crud, models
from sql_app.crud import get_db




app=APIRouter(tags=["items"])


@app.post("/items/", response_model=schemas.Item)
def create_item_for_user(
     item: schemas.ItemCreate,
        db: Session = Depends(get_db),
        auth_user: User = Depends(current_active_user)
        ):
    uuid=str(auth_user.id)
    print("uuid for post item:",uuid)
    return crud.create_user_item(db=db, item=item, uuid=uuid)


@app.post("/items/put/{item_id}", response_model=schemas.ItemDetail)
def modify_item_for_user(
        item_id: int,
        item: schemas.ItemModify,
        db: Session = Depends(get_db),
        auth_user: User = Depends(current_active_user)
):
    uuid = str(auth_user.id)
    db_item = crud.get_items_by_id(db, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    if db_item.owner_id != uuid:
        raise HTTPException(status_code=404, detail="The Item owner is not you")
    return crud.modify_user_item(db=db, item=item, item_id=item_id)



@app.post("/items/put/addstar/{item_id}", response_model=schemas.Item)
def add_item_star(
        item_id: int,
        db: Session = Depends(get_db),
        auth_user: User = Depends(current_active_user)
):
    uuid = str(auth_user.id)
    db_item= crud.get_items_by_id(db, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    return crud.modify_item_star(db, item_id, 1)


@app.post("/items/put/decreasestar/{item_id}", response_model=schemas.Item)
def decrease_item_star(     
        item_id: int,
        db: Session = Depends(get_db),
        auth_user: User = Depends(current_active_user)
):
    uuid = str(auth_user.id)
    db_item= crud.get_items_by_id(db, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    return crud.modify_item_star(db, item_id, -1)





@app.get("/items/", response_model=list[schemas.Item])
def read_items(type:int=0,skip: int = 0, limit: int = 100, keyword:str='',  db: Session = Depends(get_db)):
    items = crud.get_items(db, skip=skip, limit=limit, keyword=keyword,item_type=type)
    return items

@app.get("/items/auto-refresh/{time_tag}", response_model=list[schemas.Item])
# refresh by time_tag
def read_items_tag(time_tag:str,type:int=0,skip: int = 0, limit: int = 100, keyword:str='', db: Session = Depends(get_db)):
    print(f'Tag:{time_tag}')
    items = crud.get_items(db, skip=skip, limit=limit, keyword=keyword, item_type=type)
    return items

@app.get("/items/{item_id}", response_model=schemas.ItemDetail)
def read_item_detail( item_id:int,db: Session = Depends(get_db)):
    item = crud.get_items_by_id(db, id=item_id)
    return item








@app.get("/items/users/{user_uuid}", response_model=list[schemas.Item])
def read_items(user_uuid:str, type:int=0,keyword:str='', db: Session = Depends(get_db)):
    # print("user_uuid:",user_uuid)
    items = crud.get_items_by_uuid(db, uuid=user_uuid,keyword=keyword, item_type=type)
    if not items:
        raise HTTPException(status_code=404,detail="Items not found")
    return items


@app.post("/uploadimage/",dependencies=[Depends(current_active_user)], response_model=schemas.ImageUploadAck)
async def upload_simple_image(file: UploadFile = File(...)):
    try:
        src=await uploadImageFile(file)
        return {"src":src,"name":file.filename}
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))




@app.post("/uploadimage/{item_id}",response_model=schemas.Image)
async def upload_image(item_id:int,
                       file: UploadFile,
                       db: Session = Depends(get_db),
                       auth_user=Depends(current_active_user)):
    # 上传的时候，使用multipart/form-data格式，file是一个文件对象，可以直接保存，key采用file，即本函数的变量名称，value是文件对象
    uuid:str=str(auth_user.id)
    item = crud.get_items_by_id(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    if item.owner_id!=uuid:
        raise HTTPException(status_code=404, detail="The Item owner is not you")
    try:
        image_url = await uploadImageFile(file)
        return crud.create_image(db=db, image=schemas.ImageCreate(name=file.filename,url=image_url), uuid=uuid, item_id=item_id)
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))


@app.post("/modifyimage/{image_id}",response_model=schemas.Image)
async def modify_image(image_id:int,image_modify: schemas.ImageModify,
                       db: Session = Depends(get_db),
                       auth_user=Depends(current_active_user)):
    uuid:str=str(auth_user.id)
    item = crud.get_image(db, image_id)
    if not item:
        raise HTTPException(status_code=404, detail="Image not found")
    if item.owner_id!=uuid:
        raise HTTPException(status_code=404, detail="The Image owner is not you")
    try:
        return crud.modify_img_by_id(db=db, image=image_modify, img_id=image_id)
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))


@app.post("/modifyimage/{item_id}/{image_id}",response_model=schemas.Image)
async def add_modify_image(item_id:int,image_id:int,image_modify: schemas.ImageModify,
                       db: Session = Depends(get_db),
                       auth_user=Depends(current_active_user)):
    uuid:str=str(auth_user.id)
    item = crud.get_items_by_id(db, id=item_id)
    # item = crud.get_image(db, image_id)
    if not item:
        raise HTTPException(status_code=404, detail="Image not found")
    if item.owner_id!=uuid:
        raise HTTPException(status_code=404, detail="The Image owner is not you")
    try:
        if image_id==0:
            return crud.create_image_detail(db=db,image=image_modify,uuid=uuid, item_id=item_id)
        else:
            image_item = crud.get_image(db, image_id)
            if not image_item:
                return crud.create_image_detail(db=db, image=image_modify, uuid=uuid, item_id=item_id)
            else:
                return crud.modify_img_by_id(db=db, image=image_modify, img_id=image_id)
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))


@app.delete("/deleteimage-byid/{image_id}",response_model=schemas.Image)
async def delete_image(image_id:int,
                       db: Session = Depends(get_db),
                       auth_user=Depends(current_active_user)):
    uuid:str=str(auth_user.id)
    item = crud.get_image(db, image_id)
    if not item:
        raise HTTPException(status_code=404, detail="Image not found")
    if item.owner_id!=uuid:
        raise HTTPException(status_code=404, detail="The Image owner is not you")
    try:
        return crud.delete_img_by_id(db=db, img_id=image_id)
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))


@app.delete("/deleteimage-bypath/images/{path}",response_model=schemas.DeleteAck)
# 需要改进，任何登录用户都可以删除图片，没有进行权限检查，可以通过建表或者建图片目录来限制，图片目录中应该只有用户自己的图片，这样就不会删除其他用户的图片
# 图片目录可以使用用户的uuid作为目录名，这样就不会有重名的问题
async def delete_image(path:str,
                       auth_user=Depends(current_active_user)):
    uuid: str = str(auth_user.id)
    print(f'delete file for path:{path} by {uuid}')
    try:
        return crud.delete_img_by_path(path)
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))


@app.delete("/deleteitem-byid/{item_id}", response_model=schemas.DeleteAck)
async def delete_item(item_id:int,
                       db: Session = Depends(get_db),
                       auth_user=Depends(current_active_user)):
    uuid:str=str(auth_user.id)
    item = crud.get_items_by_id(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    # 超级用户可以删除item
    if item.owner_id!=uuid and not auth_user.is_superuser:
        raise HTTPException(status_code=404, detail="The Item owner is not you")
    try:
        s= crud.delete_item_by_item(db=db, db_item=item)
        return {'ack':s}
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))


async def uploadImageFile(file):
    contents = await file.read()
    # 给出1970年1月1日到现在的秒数，作为文件名
    current_time = int(time.time() * 1000)
    unique_id = uuid.uuid4().hex[:4]
    
    # 获取文件的扩展名，确保即使filename为空也能处理
    file_extension = ""
    if file.filename:
        _, file_extension = os.path.splitext(file.filename)
    
    # 如果没有扩展名，尝试从content-type推断
    if not file_extension and file.content_type:
        from mimetypes import guess_extension
        file_extension = guess_extension(file.content_type) or ""
    
    new_file_name = f"{current_time}_{unique_id}{file_extension}"
    with open(f"images/{new_file_name}", "wb") as f:
        # with as 可以自动处理异常，会调用对象的__enter__和__exit__方法，在__exit__方法里关闭文件，并处理可能存在的异常
        f.write(contents)
    image_url = f"/images/{new_file_name}"
    print(f"Uploaded file: {file.filename} -> {image_url}")
    return image_url


#显示images文件夹下的图片
@app.get("/images/{image_path}")
async def get_image(image_path:str):
    try:
        with open(f"images/{image_path}", "rb") as f:
            contents= f.read()
        mime_type,_=mimetypes.guess_type(image_path)
        return Response(content=contents,media_type=mime_type)
    except Exception as e:
        raise HTTPException(status_code=404,detail=str(e))


@app.post("/comments/{item_id}", response_model=list[schemas.CommentDetail])
def create_comment_for_item(
        item_id: int,
        comment: schemas.CommentCreate,
        db: Session = Depends(get_db),
        auth_user: User = Depends(current_active_user)
):
    uuid = str(auth_user.id)
    db_item = crud.get_items_by_id(db, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    crud.create_comment(db,item_id=item_id,uuid=uuid,comment=comment)
    return crud.get_comment_by_itemId(db,item_id)


# ========== 二级评论功能：添加创建回复的接口 ==========
@app.post("/replies/{comment_id}", response_model=schemas.ReplyShow)
def create_reply_for_comment(
        comment_id: int,
        reply: schemas.ReplyCreate,
        db: Session = Depends(get_db),
        auth_user: User = Depends(current_active_user)
):
    """为指定评论创建回复（二级评论）"""
    uuid = str(auth_user.id)
    
    # 验证父评论是否存在
    parent_comment = crud.get_comment_byid(db, comment_id)
    if not parent_comment:
        raise HTTPException(status_code=404, detail="Parent comment not found")
    
    # 创建回复并获取返回的回复对象
    new_reply = crud.create_reply(db, comment_id=comment_id, uuid=uuid, reply=reply)
    
    # 返回新创建的回复对象（包含正确的ID）
    return new_reply

@app.post("/upload-comment-image/{comment_id}", response_model=schemas.CommentImage)
async def upload_comment_image(
        comment_id: int,
        file: UploadFile,
        db: Session = Depends(get_db),
        auth_user=Depends(current_active_user)
):
    uuid = str(auth_user.id)
    comment = crud.get_comment_byid(db, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    if comment.owner_id != uuid:
        raise HTTPException(status_code=403, detail="You can only upload images to your own comments")

    try:
        print(f"Original filename: {file.filename}")
        image_url = await uploadImageFile(file)
        print(f"Generated image URL: {image_url}")
        
        # 验证URL是否包含扩展名
        if not image_url or '.' not in image_url.split('/')[-1]:
            print(f"Warning: Image URL may be missing extension: {image_url}")
        
        return crud.create_comment_image(
            db=db,
            image=schemas.CommentImageCreate(name=file.filename, url=image_url),
            uuid=uuid,
            comment_id=comment_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/modify-comment-image/{image_id}", response_model=schemas.CommentImage)
async def modify_comment_image(
        image_id: int,
        image_modify: schemas.CommentImageModify,
        db: Session = Depends(get_db),
        auth_user=Depends(current_active_user)
):
    uuid = str(auth_user.id)
    image = crud.get_comment_image(db, image_id)
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    if image.owner_id != uuid:
        raise HTTPException(status_code=403, detail="You can only modify your own images")

    try:
        return crud.modify_comment_image_by_id(db=db, image=image_modify, img_id=image_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/delete-comment-image/{image_id}", response_model=schemas.CommentImage)
async def delete_comment_image(
        image_id: int,
        db: Session = Depends(get_db),
        auth_user=Depends(current_active_user)
):
    uuid = str(auth_user.id)
    image = crud.get_comment_image(db, image_id)
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    if image.owner_id != uuid:
        raise HTTPException(status_code=403, detail="You can only delete your own images")

    try:
        return crud.delete_comment_image_by_id(db=db, img_id=image_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 二级评论功能：添加回复图片上传接口 ==========
@app.post("/upload-reply-image/{reply_id}", response_model=schemas.ReplyImageSimple)
async def upload_reply_image(
        reply_id: int,
        file: UploadFile,
        db: Session = Depends(get_db),
        auth_user=Depends(current_active_user)
):
    """为回复上传图片"""
    uuid = str(auth_user.id)
    reply = crud.get_reply_byid(db, reply_id)
    
    if not reply:
        raise HTTPException(status_code=404, detail="Reply not found")
    
    if reply.owner_id != uuid:
        raise HTTPException(status_code=403, detail="You can only upload images to your own replies")
    
    try:
        image_url = await uploadImageFile(file)
        return crud.create_reply_image(
            db=db,
            image=schemas.ReplyImageCreate(name=file.filename, url=image_url),
            uuid=uuid,
            reply_id=reply_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/modify-reply-image/{image_id}", response_model=schemas.ReplyImageSimple)
async def modify_reply_image(
        image_id: int,
        image_modify: schemas.ReplyImageModify,
        db: Session = Depends(get_db),
        auth_user=Depends(current_active_user)
):
    """修改回复图片"""
    uuid = str(auth_user.id)
    image = crud.get_reply_image(db, image_id)
    
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    if image.owner_id != uuid:
        raise HTTPException(status_code=403, detail="You can only modify your own images")
    
    try:
        return crud.modify_reply_image_by_id(db=db, image=image_modify, img_id=image_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/delete-reply-image/{image_id}", response_model=schemas.ReplyImageSimple)
async def delete_reply_image(
        image_id: int,
        db: Session = Depends(get_db),
        auth_user=Depends(current_active_user)
):
    """删除回复图片"""
    uuid = str(auth_user.id)
    image = crud.get_reply_image(db, image_id)
    
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    if image.owner_id != uuid:
        raise HTTPException(status_code=403, detail="You can only delete your own images")
    
    try:
        return crud.delete_reply_image_by_id(db=db, img_id=image_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/comments/by-user/{uuid}", response_model=list[schemas.CommentDetail])
def get_comment_by_uuid(
        uuid: str,
        db: Session = Depends(get_db),
        auth_user: User = Depends(current_active_user)
):
    db_item = crud.get_comment_by_ownerId(db, uuid=uuid)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    return db_item

@app.get("/comments/by-itemid/{item_id}", response_model=list[schemas.CommentDetail])
def get_comment_by_itemId(
        item_id: int,
        db: Session = Depends(get_db),
):
    db_item = crud.get_comment_by_itemId(db, item_id=item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    return db_item


@app.get("/comments/auto-refresh/by-itemid/{item_id}/{time_tag}", response_model=list[schemas.CommentDetail])
# refresh by time_tag
def get_comment_by_itemId_tag(
        item_id: int,
        time_tag:str,
        db: Session = Depends(get_db),
):
    db_item = crud.get_comment_by_itemId(db, item_id=item_id)
    print(f'tag:{time_tag}')
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    return db_item



@app.get("/comments/mine/", response_model=list[schemas.CommentDetail])
def get_comment_by_mine(
        keyword: str = '',
        db: Session = Depends(get_db),
        auth_user: User = Depends(current_active_user)
):
    uuid:str=str(auth_user.id)
    db_item = crud.get_comment_by_ownerId(db, uuid=uuid, keyword=keyword)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    return db_item


@app.delete("/delete-comment/{comment_id}", response_model=schemas.DeleteAck)
async def delete_comment(comment_id:int,
                       db: Session = Depends(get_db),
                       auth_user=Depends(current_active_user)):
    uuid:str=str(auth_user.id)
    item = crud.get_comment_byid(db, comment_id)
    if not item:
        raise HTTPException(status_code=404, detail="Comment not found")
    if item.owner_id!=uuid and not auth_user.is_superuser:
        raise HTTPException(status_code=404, detail="The Comment owner is not you")
    try:
        # 删除一级评论的图片
        for image in item.images:
            crud.delete_comment_image_by_id(db, image.id)
        
        # ========== 二级评论功能：级联删除该评论下的所有回复及其图片 ==========
        replies = db.query(models.Reply).filter(models.Reply.comment_id == comment_id).all()
        for reply in replies:
            # 删除回复的图片
            for reply_image in reply.images:
                crud.delete_reply_image_by_id(db, reply_image.id)
            # 删除回复
            db.delete(reply)
        
        # 删除一级评论
        db.delete(item)
        db.commit()
        return {'ack':f'Comment {comment_id} deleted'}
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))


# ========== 二级评论功能：添加删除回复的接口 ==========
@app.delete("/delete-reply/{reply_id}", response_model=schemas.DeleteAck)
async def delete_reply(reply_id: int,
                       db: Session = Depends(get_db),
                       auth_user=Depends(current_active_user)):
    """删除回复（二级评论）"""
    uuid = str(auth_user.id)
    reply = crud.get_reply_byid(db, reply_id)
    
    if not reply:
        raise HTTPException(status_code=404, detail="Reply not found")
    
    if reply.owner_id != uuid and not auth_user.is_superuser:
        raise HTTPException(status_code=403, detail="You can only delete your own replies")
    
    try:
        # 删除回复的图片
        for image in reply.images:
            crud.delete_reply_image_by_id(db, image.id)
        
        # 删除回复
        db.delete(reply)
        db.commit()
        return {'ack': f'Reply {reply_id} deleted'}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/items/toggle-star/{item_id}", response_model=schemas.StarToggleResponse)
def toggle_item_star(
        item_id: int,
        db: Session = Depends(get_db),
        auth_user: User = Depends(current_active_user)
):
    uuid = str(auth_user.id)
    db_item = crud.get_items_by_id(db, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")

    result = crud.toggle_star(db, uuid, item_id)
    return result


@app.get("/items/is-starred/{item_id}")
def check_if_starred(
        item_id: int,
        db: Session = Depends(get_db),
        auth_user: User = Depends(current_active_user)
):
    uuid = str(auth_user.id)
    db_item = crud.get_items_by_id(db, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")

    starred = crud.is_user_starred_item(db, uuid, item_id)
    return {"item_id": item_id, "user_id": uuid, "starred": starred}


@app.get("/items/my-stars/", response_model=list[schemas.Item])
def get_my_starred_items(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db),
        auth_user: User = Depends(current_active_user)
):
    uuid = str(auth_user.id)
    stars = crud.get_user_stars(db, uuid, skip, limit)
    item_ids = [star.item_id for star in stars]
    items = db.query(models.Item).filter(models.Item.id.in_(item_ids)).all()
    return items


@app.get("/items/star-count/{item_id}")
def get_item_star_count(
        item_id: int,
        db: Session = Depends(get_db)
):
    db_item = crud.get_items_by_id(db, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")

    stars = crud.get_item_stars(db, item_id)
    return {"item_id": item_id, "star_count": len(stars)}
