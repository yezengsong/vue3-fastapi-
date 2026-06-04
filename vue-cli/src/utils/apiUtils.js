import axios from "axios";
import qs from "qs";
import { useUserStore } from "@/store/user";
import { alterFail, showFail, showSuccess} from "@/utils/showMessages";
import { gotoLogin } from "@/router/my-router";
import { baseUrl } from "@/store/basic-data";
import {ref, watch, watchEffect} from "vue";
let userStore;

const url = baseUrl
axios.defaults.baseURL = url;
export const axiosClient = axios.create({
    baseURL:url,
    timeout:3000,
})
axiosClient.interceptors.request.use(config=>{
    config.headers['authorization'] = userStore?.token
    return config
})
axiosClient.interceptors.response.use(res=>{
    if(res.status>=200&&res.status<300){
        showSuccess(res?.config?.url,res)
    }else {
        showFail(res?.config?.url,res)
    }
    return Promise.resolve(res)
},error =>{
    // 对于预期的404错误（如获取评论列表时文章无评论），不显示错误提示
    const isExpected404 = error.config?.url?.includes('/comments/by-itemid/') 
                         && error.response?.status === 404;
    
    if (!isExpected404) {
        showFail(error?.config?.url,error)
    }
    return Promise.reject(error)
})
export async function apiLogin(loginData) {
    userStore = useUserStore()
    try {
        let res = await axiosClient.post('auth/jwt/login', qs.stringify(loginData))
        if(res){
            let token = 'Bearer ' + res?.data?.access_token
            userStore.setToken(token)
            userStore.setLoginState(true)
            userStore.setUserName(loginData.username)
            userStore.setPassword(loginData.password)
            await apiGetProfile()
            return Promise.resolve(res?.data)
        }else {
            userStore.setLoginState(false)
            alterFail(apiLogin.name, '登录发生错误，服务端无响应')
        }
    }catch (e) {
        userStore.setLoginState(false)
        alterFail(apiLogin.name, e?.message)
    }
}
export async function apiGetProfile(){
    userStore = useUserStore()
    try {
        let res = await axiosClient.get('users/me')
        let userData = res?.data
        userStore.setUser(userData)
        return Promise.resolve(userData)
    }catch (e) {
        alterFail(apiGetProfile.name, e?.message)
    }
}
export async function apiLogout() {
    userStore = useUserStore()
    let res
    try {
        res = await axiosClient.post('/auth/jwt/logout')
        userStore.setLoginState(false)
        userStore.setToken("")
        userStore.setUser({})
        userStore.setUserDetail({})
        return Promise.resolve(res.data?res.data:res?.statusText)
    } catch (e) {
        alterFail(apiLogout.name, e?.message)
        if(res?.status && res.status === 401){
            userStore.setLoginState(false)
            userStore.setToken("")
            userStore.setUser({})
            userStore.setUserDetail({})
        }
        gotoLogin()
    }
}
async function autoLogin(error) {
    if (error.status === 401) {
        userStore = useUserStore()
        let loginData = {
            username: userStore.userName,
            password: userStore.getDecodedPwd
        }
        let data = await apiLogin(loginData)
        return Promise.resolve(data)
    } else {
        alterFail(error?.message)
    }
}
export async function apiDeleteImageByPath(path) {
    console.log(apiDeleteImageByPath.name, path)
    if (path) {
        try {
            let data = await axiosClient.delete('/deleteimage-bypath' + path);
            showSuccess(apiDeleteImageByPath.name, data)
            return Promise.resolve(data);
        } catch (error) {
            let login = await autoLogin(error)
            if (login) {
                try {
                    let data = await axiosClient
                        .delete('/deleteimage-bypath' + path);
                    showSuccess(apiDeleteImageByPath.name, data)
                    return Promise.resolve(data);
                } catch(e) {
                    alterFail(apiDeleteImageByPath.name, e?.message)
                }
            }
        }
    }   else {
        alterFail(apiDeleteImageByPath.name, '待删除文件 path 不能为空')
    }
}
export async function apiDeleteImageById(id){
    try {
        let res = await axiosClient.delete(`/deleteimage-byid/${id}`);
        return Promise.resolve(res?.data);
    } catch (error) {
        alterFail(apiDeleteItemById.name, error?.message)
    }
}
export async function apiGetDetailProfile(){
    userStore = useUserStore()
    try {
        let res = await axiosClient.get('users/mine/')
        let userData = res?.data
        userStore.setUserDetail(userData)
        return Promise.resolve(userData)
    } catch (e) {
        // 如果是 401 错误，说明 token 失效或未登录
        if (e?.response?.status === 401) {
            console.warn('Token expired or invalid')
            // 不清除用户数据，不自动跳转
            // 让调用方决定如何处理
            return Promise.reject(new Error('Unauthorized'))
        }
        // 其他错误才显示通知
        alterFail(apiGetDetailProfile.name, e?.message)
        return Promise.reject(e)
    }
}
export async function apiRenameMe(postData){
    try {
        let data = await axiosClient.post('/users/rename/', postData)
        showSuccess(apiRenameMe.name, data)
        return Promise.resolve(data)
    } catch (e){
        alterFail(apiRenameMe.name, e?.message)
    }
}
export async function apiModifyPassword(password){
    try {
        let user = await apiGetProfile()
        if (user) {
            user.password = password
            let res = await axiosClient.patch('/users/me', user)
            if(res?.data) {
                showSuccess(apiModifyPassword.name, res?.data)
                return Promise.resolve(res.data)
            } else {
                alterFail(apiModifyPassword.name, "Fail to modify password")
            }
        } else {
            alterFail(apiModifyPassword.name, "Fail to modify password")
        }
    } catch (e){
        alterFail(apiRenameMe.name, e?.message)
    }
}
export async function apiRegister(postData) {
    postData.is_active = true
    postData.is_superuser = false
    postData.is_verified = false
    try {
        let res = await axiosClient.post('/auth/register', postData)
        if (res?.data) {
            let loginData = {username: postData.email, password: postData.password}
            await apiLogin(loginData)
            let out = await apiRenameMe({name: postData.email, avatar: ""})
            showSuccess(apiRegister.name, out.data)
            return Promise.resolve(out.data)
        } else {
            alterFail(apiRegister.name, "Fail to register")
        }
    } catch (e) {
        let detail = e?.response?.data?.detail
        alterFail(apiRegister.name, detail ? detail : e?.message)
    }
}
export function apiGetAllItemsRefresh(timeCounter, query = ref('skip=0&limit=100'), key = ref('')) {
    let list = ref(null)
    let error = ref(null)
    let isLoading = ref(true)
    let url
    watchEffect(() => {
        let keyword = key.value
        url = `/items/auto-refresh/${timeCounter.value}?${query.value}`
        if(keyword) {
            url = `${url}&keyword=${keyword}`
        }
        isLoading.value = true
        axiosClient.get(url).then(res => {
            if (res?.data) {
                list.value = res.data
            }
            isLoading.value = false
            error.value = null
        }) .catch(e => {
            error.value = e?.message?e.message:JSON.stringify(e, null, 1)
            isLoading.value = false
        })
    })
    return {list, error, isLoading}
}
export async function loginOnLaunch() {
    userStore = useUserStore()
    if (userStore.isLogin) {
        let loginData = {
            username: userStore.userName,
            password: userStore.getDecodedPwd
        }
        try {
            let data = await apiLogin(loginData)
            if(data){
                let userDetail = await apiGetDetailProfile()
                if(userDetail){
                    userStore.setUserDetail(userDetail)
                }
                return Promise.resolve(data)
            }else {
                return Promise.reject("Login failed")
            }
        } catch (e) {
            return Promise.reject(e)
        }
    }
}
export function apiGetAllItemsByUserId(timeCounter, user_UUID, query = ref('')) {
    let list = ref([])
    let error = ref(null)
    let isLoading = ref(true)
    let url
    let watchData = [timeCounter, user_UUID, query]
    watch(watchData, () => {
        let q = query.value
        let uuid = user_UUID.value
        if(!uuid) {
            list.value = null
            isLoading.value = false
        } else {
            url = `/items/users/${uuid}`
            if (q) {
                url = `${url}?keyword=${q}`
            }
            isLoading.value = true
            axiosClient.get(url).then(res => {
                if (res?.data) {
                    list.value = res.data
                }
                isLoading.value = false
                error.value = null
            }).catch(e => {
                if (e.status === 404) {
                    list.value = []
                    error.value = null
                } else {
                    error.value = e?.message ? e.message
                        : JSON.stringify(e, null, 1)
                }
                isLoading.value = false
            })
        }
    })
    return {list, error, isLoading}
}
export function apiGetAllItemsByUsersId(counter, userId) {
    let list = ref([])
    let error = ref(null)
    let isLoading = ref(true)
    let url
    let watchData = [counter, userId]
    watch(watchData, () => {
        let uuid = userId.value
        if(!uuid) {
            list.value = null
            isLoading.value = false
        } else {
            url = `/items/users/${uuid}`
            isLoading.value = true
            axiosClient.get(url).then(res => {
                if (res?.data) {
                    list.value = res.data
                }
                isLoading.value = false
                error.value = null
            }).catch(e => {
                if (e.status === 404) {
                    list.value = []
                    error.value = null
                } else {
                    error.value = e?.message ? e.message
                        : JSON.stringify(e, null, 1)
                }
                isLoading.value = false
            })
        }

    },{ immediate: true })
    return {list, error, isLoading}
}
export async function apiDeleteItemById(itemId) {
    try {
        let comments = [];
        try {
            const res = await axiosClient.get('/comments/by-itemid/' + itemId);
            if (res?.data) {
                comments = res.data;
            }
        } catch (e) {
            if (e.response?.status !== 404) {
                showFail(apiDeleteItemById.name, e);
            }
        }
        
        for (const comment of comments) {
            if (comment.images && comment.images.length > 0) {
                for (const img of comment.images) {
                    try {
                        await apiDeleteCommentImage(img.id);
                    } catch (e) {
                        console.error(`    删除图片失败:`, e.message);
                    }
                }
            }
            
            if (comment.replies && comment.replies.length > 0) {
                for (const reply of comment.replies) {
                    if (reply.images && reply.images.length > 0) {
                        for (const img of reply.images) {
                            try {
                                await apiDeleteReplyImage(img.id);
                            } catch (e) {
                                console.error(`        删除图片失败:`, e.message);
                            }
                        }
                    }
                    
                    try {
                        await apiDeleteReplyById(reply.id);
                    } catch (e) {
                        console.error(`      删除二级评论失败:`, e.message);
                    }
                }
            }
            
            try {
                await apiDeleteCommentById(comment.id);
            } catch (e) {
                console.error(`  删除一级评论失败:`, e.message);
            }
        }
        
        let res = await axiosClient.delete('/deleteitem-byid/' + itemId);
        showSuccess(apiDeleteItemById.name, '文章及所有相关内容已删除');
        return Promise.resolve(res?.data);
    } catch (error) {
        alterFail(apiDeleteItemById.name, error?.message);
        return Promise.reject(error);
    }
}
export async function apiAddOrEditImageById(itemId, params) {
    try {
        let res = await axiosClient.post(`/modifyimage/${itemId}/${params.id}`, params);
        return Promise.resolve(res?.data)
    } catch (error) {
        alterFail(apiAddOrEditImageById.name, error?.message)
    }
}
export async function apiPostItemTitle(params) {
    try {
        let res = await axiosClient.post('/items/', params);
        return Promise.resolve(res?.data);
    } catch (error) {
        alterFail(apiPostItemTitle.name, error?.message)
    }
}
export async function apiModifyItemTitle(itemId, params) {
    try {
        let res = await axiosClient.post('/items/put/' + itemId, params);
        return Promise.resolve(res?.data);
    } catch (error) {
        alterFail(apiModifyItemTitle.name, error?.message)
    }
}
export function apiGetItemById(itemId, refreshCount = ref(0)) {
    const error = ref(null)
    const itemData = ref(null)
    const isLoading = ref(true)
    watch(refreshCount, () => {
        isLoading.value = true
        axiosClient.get('/items/' + itemId)
            .then(res => {
                console.log('res', res)
                if(res?.data) {
                    itemData.value = res.data
                    console.log(apiGetItemById.name, 'itemData', itemData)
                }
                isLoading.value = false
                error.value = null
            }) .catch(e => {
            alterFail(apiGetItemById.name, e?.message)
            error.value = e?.message
            isLoading.value = false
        })
    })
    return {itemData, error, isLoading}
}
export function apiGetCommentsByItemId(counter, itemId) {
    const comments = ref(null)
    const error = ref(null)
    const isLoading = ref(false)
    // 添加一个标记来跟踪上一次的计数器值
    const fetchComments = async () => {
        if (!itemId) {
            console.warn('itemId is required')
            return
        }
        if (isLoading.value) return

        let url = '/comments/by-itemid/' + itemId
        console.log('comment_url', url)
        isLoading.value = true
        try {
            const res = await axiosClient.get(url)
            if(res?.data) {
                comments.value = res.data
            }
            error.value = null
        } catch (e) {
            console.log(apiGetCommentsByItemId.name, e)
            if(e.response?.status === 404) {
                showFail(apiGetCommentsByItemId.name, e)
                comments.value = []
            } else {
                alterFail(apiGetCommentsByItemId.name, e?.message)
                error.value = e?.message
            }
        } finally {
            isLoading.value = false
        }
    }
    // 使用 watch 而不是 watchEffect，只在实际变化时触发
    watch(() => counter?.value, (newVal, oldVal) => {
        // 只有当值真的变化了才触发请求
        if (newVal !== oldVal) {
            console.log('Counter changed from', oldVal, 'to', newVal)
            fetchComments()
        }
    })

    return {comments, error, isLoading}
}
export async function apiDeleteCommentById(commentId) {
    try {
        let res = await axiosClient.delete('/delete-comment/' + commentId);
        return Promise.resolve(res?.data);
    } catch (error) {
        alterFail(apiDeleteCommentById.name, error?.message)
    }
}
export async function apiPostComment(itemId, params) {
    try {
        let res = await axiosClient.post('/comments/' + itemId, params);
        return Promise.resolve(res?.data);
    } catch (error) {
        alterFail(apiPostComment.name, error?.message)
    }
}
export async function apiPostReply(commentId, params) {
    try {
        let res = await axiosClient.post(`/replies/${commentId}`, params);
        return Promise.resolve(res?.data);
    } catch (error) {
        alterFail(apiPostReply.name, error?.message)
    }
}
export async function apiDeleteReplyById(replyId) {
    try {
        let res = await axiosClient.delete('/delete-reply/' + replyId);
        return Promise.resolve(res?.data);
    } catch (error) {
        alterFail(apiDeleteReplyById.name, error?.message)
    }
}
export async function apiUploadReplyImage(replyId, file) {
    try {
        const formData = new FormData();
        formData.append('file', file);
        let res = await axiosClient.post(`/upload-reply-image/${replyId}`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        });
        return Promise.resolve(res?.data);
    } catch (error) {
        alterFail(apiUploadReplyImage.name, error?.message)
        return Promise.reject(error)
    }
}
export async function apiDeleteReplyImage(imageId) {
    try {
        let res = await axiosClient.delete('/delete-reply-image/' + imageId);
        return Promise.resolve(res?.data);
    } catch (error) {
        alterFail(apiDeleteReplyImage.name, error?.message)
    }
}
export async function apiUploadCommentImage(commentId, file) {
    try {
        const formData = new FormData();
        formData.append('file', file);
        let res = await axiosClient.post(`/upload-comment-image/${commentId}`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        });
        return Promise.resolve(res?.data);
    } catch (error) {
        alterFail(apiUploadCommentImage.name, error?.message)
        return Promise.reject(error)
    }
}
export async function apiDeleteCommentImage(imageId) {
    try {
        let res = await axiosClient.delete('/delete-comment-image/' + imageId);
        return Promise.resolve(res?.data);
    } catch (error) {
        alterFail(apiDeleteCommentImage.name, error?.message)
    }
}
export async function apiToggleItemStar(itemId) {
    try {
        let res = await axiosClient.post(`/items/toggle-star/${itemId}`);
        return Promise.resolve(res?.data)
    } catch (error) {
        alterFail(apiToggleItemStar.name, error?.message)
    }
}
export async function apiGetMyStarredItemIds() {
    try {
        let res = await axiosClient.get('/items/my-stars/');
        if (res?.data) {
            return Promise.resolve(res.data.map(item => item.id))
        }
        return Promise.resolve([])
    } catch (error) {
        console.error('Failed to get starred items:', error?.message)
        return Promise.resolve([])
    }
}
export function apiGetMyComments(counter, query = ref('')) {
    const comments = ref([])
    const error = ref(null)
    const isLoading = ref(true)
    const watchData = [counter, query]
    watch(watchData, () => {
        let q = query.value
        let url = '/comments/mine/'
        if (q) {
            url = `${url}?keyword=${q}`
        }
        isLoading.value = true
        axiosClient.get(url)
            .then(res => {
                if (res?.data) {
                    comments.value = res.data
                }
                isLoading.value = false
                error.value = null
            }).catch(e => {
                if(e.status === 404 || e.status === 401) {
                    comments.value = []
                    error.value = null
                } else {
                    error.value = e?.message ? e.message : JSON.stringify(e, null, 1)
                }
                isLoading.value = false
            })
    })
    return {comments, error, isLoading}
}
export async function apiPostItemDetail(itemIdRef, titleForm, imgContents) {
    // 安全获取 itemId 值
    let itemId = 0;
    if (itemIdRef && typeof itemIdRef === 'object' && 'value' in itemIdRef) {
        itemId = itemIdRef.value ?? 0;
    } else {
        itemId = itemIdRef ?? 0;
    }

    // 如果 itemId 无效（0, undefined, null），则创建新文章
    if (!itemId || itemId === 0) {
        const item = await apiPostItemTitle(titleForm);
        // 更新外部 ref（如果存在）
        if (itemIdRef && typeof itemIdRef === 'object' && 'value' in itemIdRef) {
            itemIdRef.value = item.id;
        }
        itemId = item.id;
    } else {
        await apiModifyItemTitle(itemId, titleForm);
    }

    // 处理图片片段，使用最终确定的 itemId（数字）
    for (const imgContent of imgContents) {
        await apiAddOrEditImageById(itemId, imgContent);
    }

    return itemId;
}



