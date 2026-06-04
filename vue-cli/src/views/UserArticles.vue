<script setup lang="js">
import {onActivated, ref} from "vue";
import {gotoLogin, gotoBack} from "@/router/my-router";
import {apiGetAllItemsByUsersId} from "@/utils/apiUtils";
import ErrorState from "@/components/ErrorState.vue";
import ArticleList from "@/components/ArticleList.vue";
import {useUserStore} from "@/store/user";
import {storeToRefs} from "pinia";
import {useScrollPos} from "@/utils/scrollUtils";
import {useRoute} from "vue-router";
import MyHead from "@/components/MyHead.vue";

const route = useRoute()
// 从路由参数中获取 userId
const userId = ref(route.params.uuid||'')
const counter=ref(0)
const useUser = useUserStore()
const {isLogin} = storeToRefs(useUser)
const {list, error, isLoading}=apiGetAllItemsByUsersId(counter, userId)

console.log('路由参数 uuid:', route.params.uuid);
useScrollPos()
function refresh(){
  counter.value++
}
onActivated(()=>{
  refresh()
})
console.log('list data:', list.value)
</script>

<template>
  <MyHead left-show @click-back="gotoBack"></MyHead>
  <ErrorState v-if="error" :error="error"
              :isLoading="isLoading"
              @refreshFun="refresh">
  </ErrorState>
  <ArticleList :items="list"
               @onRefresh="refresh">
  </ArticleList>
  <div v-if="!isLogin" class="center">
    <nut-button type="info" @click="gotoLogin">去登录界面</nut-button>
  </div>
</template>

<style scoped>
.center{
  display: flex;
  justify-content: center;
  margin-top: 10px;
}
</style>