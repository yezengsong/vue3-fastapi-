<script setup lang="js">
import { IconThumbUp, IconMessage, IconDelete } from "@arco-design/web-vue/es/icon";
import { reactive, ref } from "vue";
import { gotoShowComment, gotoShowArticle} from "@/router/my-router";
import { formatDateTime } from "@/utils/formatUtils";
import { imageBaseUrl } from "@/store/basic-data";
import { apiDeleteItemById } from "@/utils/apiUtils";
import CustomDialog from './CustomDialog.vue';

const showDialog = ref(false)
const dialogTitle = ref('')
const dialogMessage = ref('')
const currentItem = ref(null)

const props = defineProps({
  items:{
    type:Array,
    default:()=>[
        reactive({
          title: "",
          description: "",
          src: "",
          price: 0,
          vipPrice: 0,
          content: "",
          id: 0,
          modify_time: "",
          star: 0,
          owner: {
            name: "",
            avatar: ""
          },
          comment_count: 0,
        }),
    ]
  }
})
const emits=defineEmits(['onRefresh'])
async function dealDelete() {
  try {
    await apiDeleteItemById(currentItem.value.id)
    emits('onRefresh')
  } catch (error) {
    console.error('Error deleting item:', error);
  }
}
function confirmDelete(item){
  currentItem.value = item
  dialogTitle.value = '确认删除'
  dialogMessage.value = `确定要删除 "${item.title}" 吗？`
  showDialog.value = true
}
function handleConfirm() {
  dealDelete()
}
function getTitleMeta(item){
  return item.owner.name + ' ' + formatDateTime(item.modify_time,true)
}
</script>

<template>
  <CustomDialog
    v-model="showDialog"
    :title="dialogTitle"
    :message="dialogMessage"
    confirm-text="删除"
    cancel-text="取消"
    confirm-color="negative"
    @confirm="handleConfirm"
  />

  <a-list class="list-demo-action-layout"
          :bordered="false"
          :data="props.items">
    <template #item="{ item }">
      <a-list-item class="list-demo-item" action-layout="vertical">
        <template #actions>
          <div class="list-actions">
            <a-row type="flex" justify="space-between">
              <a-col :span="8">
                <span ><IconThumbUp></IconThumbUp>{{ item.star }}</span>
              </a-col>
              <a-col :span="8">
                <span @click="gotoShowComment(item.id)">
                  <icon-message></icon-message>{{item.comment_count}}
                </span>
              </a-col>
              <a-col :span="8">
                <span @click="confirmDelete(item)">
                  <icon-delete></icon-delete>
                </span>
              </a-col>
            </a-row>
          </div>
        </template>
        <template #extra>
          <div className="image-area">
            <img alt="arco-design" :src="imageBaseUrl+item.src"
                 @click="gotoShowArticle(item.id)">
          </div>
        </template>
        <a-list-item-meta :title="getTitleMeta(item)"
                          :description="item.title"
                          @click="gotoShowArticle(item.id)">
        </a-list-item-meta>
      </a-list-item>
    </template>
    <template #empty>
      <a-empty></a-empty>
    </template>
  </a-list>
</template>

<style scoped>
  .list-demo-action-layout .image-area {
    display: block;
    width: 45vw;
    align-content: center;
    justify-content: center;
    height: 119px;
    border-radius: 2px;
    overflow: hidden;
    margin: 0 0 0 10px;
  }
  .list-demo-action-layout .image-area img{
    width: 100%;
  }
  .list-demo-action-layout .list-demo-item{
    padding: 20px 0;
    justify-content: center;
    justify-items: center;
    align-content: center;
    align-items: center;
    border-bottom: 1px solid var(--color-fill-3);
  }
  .list-demo-action-layout .arco-list-item-action .arco-icon {
    margin: 0 4px
  }
  .list-actions{
    width: 40vw;
  }
</style>