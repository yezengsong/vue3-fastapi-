<script setup lang="js">
import ErrorState from "@/components/ErrorState.vue";
import { IconDelete, IconBookmark } from "@arco-design/web-vue/es/icon";
import { onActivated, ref } from "vue";
import { apiDeleteCommentById, apiGetMyComments} from "@/utils/apiUtils";
import { imageBaseUrl } from "@/store/basic-data";
import { gotoLogin, gotoShowComment, gotoShowArticle } from "@/router/my-router";
import { formatDateTime } from "@/utils/formatUtils";
import { useUserStore } from "@/store/user";
import { storeToRefs } from "pinia";
import { QInput, QBtn } from 'quasar';
import CustomDialog from '@/components/CustomDialog.vue';

const showDialog = ref(false)
const dialogTitle = ref('')
const dialogMessage = ref('')
const currentItemToDelete = ref(null)

const counter = ref(1)
const searchVal = ref('')
const searchValCommit = ref('')
const { comments, error, isLoading } = apiGetMyComments(counter, searchVal)
const userState = useUserStore()
const isLogin = storeToRefs(userState)

function clearFun(){
  console.log('clearFun')
  searchValCommit.value = searchVal.value
  refreshFun()
}
function searchFun(){
  searchValCommit.value = searchVal.value
  console.log('search', searchValCommit.value)
  refreshFun()
}
function deleteComment(c) {
  currentItemToDelete.value = c
  dialogTitle.value = '确认删除'
  dialogMessage.value = `确定要删除这条评论吗？\n\n${c.content}`
  showDialog.value = true
}
function handleConfirmDelete() {
  if(currentItemToDelete.value) {
    apiDeleteCommentById(currentItemToDelete.value.id).then(() => {
      refreshFun()
    })
  }
}
function refreshFun(){
  counter.value ++
}
onActivated(() => {
  refreshFun()
})
</script>

<template>
  <ErrorState :error="error"
              :isLoading="isLoading"
              @refreshFun="refreshFun">
  </ErrorState>

  <CustomDialog
    v-model="showDialog"
    :title="dialogTitle"
    :message="dialogMessage"
    confirm-text="删除"
    cancel-text="取消"
    confirm-color="negative"
    @confirm="handleConfirmDelete"
  />

  <div class="comments-container">
    <div class="q-pa-md bg-white">
      <q-input
          v-model="searchVal"
          outlined
          placeholder="搜索"
          clearable
          @clear="clearFun"
          @keyup.enter="searchFun"
      >
        <template #append>
          <q-btn round flat icon="search" color="primary" @click="searchFun" />
        </template>
      </q-input>
    </div>

    <a-list>
      <a-list-item v-for="(c) in comments" :key="c.id">
        <a-list-item-meta
            :title="c.item.title"
            @click="gotoShowComment(c.item_id)">
          <template #description>
            <div>
              <span>{{ c.content }}</span>
            </div>
            <div style="font-size: xx-small">
              <span>{{ formatDateTime(c.create_time) }}</span>
            </div>
          </template>
          <template #avatar>
            <a-avatar shape="square">
              <img alt="avatar"
                   :src="imageBaseUrl+c.owner.avatar"/>
            </a-avatar>
          </template>
        </a-list-item-meta>
        <template #actions>
          <IconDelete @click="deleteComment(c)"/>
          <IconBookmark @click="gotoShowArticle(c.item_id)"/>
        </template>
      </a-list-item>
      <template #empty>
        <a-empty></a-empty>
      </template>
    </a-list>
  </div>

  <div v-if="!isLogin" class="center">
    <q-btn
      color="info"
      label="去登录页面"
      @click="gotoLogin(1)"
    />
  </div>
</template>

<style scoped>
.comments-container {
  padding: 16px;
  /* 添加底部内边距，避免被底部导航栏遮挡 */
  padding-bottom: 80px;
}
.center {
  display: flex;
  justify-content: center;
  margin-top: 10px;
  /* 添加底部内边距 */
  padding-bottom: 80px;
}
</style>