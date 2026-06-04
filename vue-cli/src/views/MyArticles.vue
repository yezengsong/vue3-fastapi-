<script setup lang="js">
import {onActivated, ref, watchEffect} from "vue";
import {gotoLogin, gotoPostArticle} from "@/router/my-router";
import {apiGetAllItemsByUserId} from "@/utils/apiUtils";
import ErrorState from "@/components/ErrorState.vue";
import ArticleList from "@/components/ArticleList.vue";
import {useUserStore} from "@/store/user";
import {storeToRefs} from "pinia";
import {useScrollPos} from "@/utils/scrollUtils";
import { QInput, QBtn } from 'quasar';

const searchVal = ref('')
const searchValCommit = ref('')
const showError = ref(false)
const counter=ref(1)
const useUser = useUserStore()
const {isLogin, uuid} = storeToRefs(useUser)
const {list, error, isLoading}=apiGetAllItemsByUserId(counter, uuid, searchVal)
useScrollPos()
function refresh(){
  counter.value++
}
function clearFun(){
  console.log('clearFun')
  searchValCommit.value = searchVal.value
  refresh()
}
function addArticle(){
  console.log('add article')
  gotoPostArticle()
}
function searchFun(){
  searchValCommit.value = searchVal.value
  console.log('search', searchValCommit.value)
  refresh()
}
onActivated(()=>{
  refresh()
})
watchEffect(() => {
  if (!isLoading.value && error.value && (!list.value || list.value.length === 0)) {
    showError.value = true
  } else {
    showError.value = false
  }
})
</script>

<template>
  <div class="my-articles-container">
    <div class="search-header">
      <q-input
        v-model="searchVal"
        outlined
        placeholder="搜索"
        class="search-input"
        clearable
        @clear="clearFun"
      >
        <template #append>
          <q-btn
            round
            flat
            icon="search"
            color="primary"
            @click="searchFun"
          />
        </template>
      </q-input>
      <q-btn
        color="red"
        label="发布文章"
        size="sm"
        @click="addArticle"
        class="publish-btn"
      />
    </div>

    <ErrorState v-if="error && !isLoading && uuid && (!list || list.length === 0)"
                :error="error"
                :isLoading="isLoading"
                @refreshFun="refresh">
    </ErrorState>

    <ArticleList :items="list"
                 @onRefresh="refresh">
    </ArticleList>

    <div v-if="!isLogin" class="center">
      <q-btn
        color="info"
        label="去登录界面"
        @click="gotoLogin"
      />
    </div>
  </div>
</template>

<style scoped>
.my-articles-container {
  /* 添加底部内边距，避免被底部导航栏遮挡 */
  padding-bottom: 80px;
}

.search-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
}
.search-input {
  flex: 1;
}
.publish-btn {
  flex-shrink: 0;
}
.center{
  display: flex;
  justify-content: center;
  margin-top: 10px;
}
</style>