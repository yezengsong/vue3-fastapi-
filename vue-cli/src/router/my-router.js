import { createRouter, createWebHashHistory } from "vue-router";
import MyLogin from "@/views/MyLogin.vue"
import MyRegister from "@/views/MyRegister.vue";
import MyHome from "@/views/MyHome.vue";
import MySettings from "@/views/MySettings.vue";
import PostArticle from "@/views/PostArticle.vue";
import ShowArticle from "@/views/ShowArticle.vue";
import ShowComment from "@/views/ShowComment.vue";
import UserArticles from "@/views/UserArticles.vue";

const routes = [
    {path: '/', component: MyHome, name:'home'},
    {path: '/login/:back?', component: MyLogin, name: 'login'},
    {path: '/register', component: MyRegister, name: 'register'},
    {path: '/settings', component: MySettings, name: 'settings'},
    {path: '/post-article', component: PostArticle, name: 'postArticle'},
    {path: '/show-article/:id', component: ShowArticle, name: 'showArticle'},
    {path: '/user-article/:uuid', component: UserArticles, name: 'userArticles'},
    {path: '/show-comment/:id', component: ShowComment, name: 'showComment', props: true},
];
const router = createRouter({
    history: createWebHashHistory(),
    scrollBehavior(to, from, savedPosition){
        if(savedPosition){
            return savedPosition
        } else {
            return {top: 0}
        }
    },
    routes,
})

export default router
export function gotoLogin(goWhere = 0) {
    router.push({name: 'login', params: {back: goWhere}})
}
export function gotoHome () {
    router.push({name: 'home'})
}
export function gotoBack() {
    router.back()
}
export function gotoRegister() {
    router.push({name: 'register'})
}
export function gotoSettings(){
    router.push({name: 'settings'})
}
export function gotoPostArticle(){
    router.push({name: 'postArticle'})
}
export function gotoShowArticle(itemId) {
    router.push({name:'showArticle', params:{id:itemId}})
}
export function gotoShowComment(itemId) {
    router.push({name:'showComment', params:{id:itemId}})
}
export function replaceToShowArticle(itemId) {
    router.replace({name:'showArticle', params:{id:itemId}})
}
export function gotoUserArticles(uuid) {
    router.push({name:'userArticles', params:{uuid}})
}
