<script setup lang="js">
import {reactive} from "vue";
import ImageUploader from "@/components/ImageUploader.vue";
import {apiDeleteImageById, apiDeleteImageByPath, apiPostItemDetail} from "@/utils/apiUtils";
import { QForm, QInput, QSpace, QBtn, QList, QItem, QItemSection } from 'quasar';

const itemId = defineModel('itemId')
const formData = defineModel('formData')
const imgContents = defineModel('imgContents')
const emits = defineEmits(['onSubmit'])

function addImageContent(){
  let orderValue = imgContents.value.length
  let imgItem = reactive({
    name: "",
    url: "",
    img_content: "",
    order: orderValue,
    id: 0
  })
  imgContents.value.push(imgItem)
}

// 重新整理所有片段的 order 字段，使其与数组索引一致
function updateOrders() {
  imgContents.value.forEach((item, idx) => {
    item.order = idx
  })
}

// 上移
function moveUp(index) {
  if (index <= 0) return
  // 交换数组元素
  const temp = imgContents.value[index - 1]
  imgContents.value[index - 1] = imgContents.value[index]
  imgContents.value[index] = temp
  // 重新整理 order
  updateOrders()
}

// 下移
function moveDown(index) {
  if (index >= imgContents.value.length - 1) return
  // 交换数组元素
  const temp = imgContents.value[index + 1]
  imgContents.value[index + 1] = imgContents.value[index]
  imgContents.value[index] = temp
  // 重新整理 order
  updateOrders()
}

async function deleteImageByItemId(item){
  let index = imgContents.value.indexOf(item)
  if (item.id > 0) {
    await apiDeleteImageById(item.id)
  } else {
    if(item?.url) {
      await apiDeleteImageByPath(item.url)
    }
  }
  imgContents.value.splice(index, 1)
  updateOrders()
}
async function onImgContentSuccess(item, resObj) {
  item.name = resObj.name
}
async function submitContent() {
  let id = await apiPostItemDetail(itemId, formData.value, imgContents.value)
  emits('onSubmit', id)
}
</script>

<template>
  <q-form class="q-gutter-y-md">
    <q-input
      v-model="formData.title"
      label="文章标题"
      outlined
      :maxlength="40"
    />
    <q-input
      v-model="formData.content"
      label="简介"
      type="textarea"
      outlined
      :rows="3"
      :maxlength="2000"
    />
    <div class="cover-image-section">
      <label class="q-mb-sm">封面图片</label>
      <ImageUploader v-model:img-src="formData.src"/>
    </div>
  </q-form>

  <q-list separator>
    <q-item
      v-for="(item, idx) in imgContents"
      :key="item.order"
      class="image-content-item"
    >
      <q-item-section>
        <q-input
          v-model="item.img_content"
          type="textarea"
          :rows="3"
          :maxlength="2000"
          outlined
        />
        <div class="image-uploader-wrapper">
          <ImageUploader
            v-model:img-src="item.url"
            @onSuccess="res=>onImgContentSuccess(item,res)"
          />
        </div>
        <div class="move-buttons q-mt-md">
          <q-btn
            size="sm"
            color="info"
            label="上移"
            :disable="idx === 0"
            @click="moveUp(idx)"
            class="q-mr-sm"
          />
          <q-btn
            size="sm"
            color="info"
            label="下移"
            :disable="idx === imgContents.length - 1"
            @click="moveDown(idx)"
          />
        </div>
      </q-item-section>
      <q-item-section side>
        <q-btn
          color="red"
          label="删除"
          size="sm"
          @click="() => deleteImageByItemId(item)"
        />
      </q-item-section>

    </q-item>
  </q-list>

  <q-space :size="20" class="q-mt-md" />
  <q-btn
    size="sm"
    color="info"
    label="添加内容"
    @click="addImageContent"
    class="q-mr-md"
  />
  <q-btn
    size="sm"
    color="primary"
    label="提交"
    @click="submitContent"
  />
</template>

<style scoped>
.cover-image-section {
  margin-top: 16px;
}
.image-content-item {
  margin-bottom: 16px;
}
.image-uploader-wrapper {
  margin-top: 8px;
}
.move-buttons {
  display: flex;
  gap: 8px;
}
</style>