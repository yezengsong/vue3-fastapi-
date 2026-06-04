<script setup lang="js">
import { computed, onMounted } from "vue";
import { imageBaseUrl } from "@/store/basic-data";
import { formatDateTime } from '@/utils/formatUtils'
import { gotoShowArticle, gotoUserArticles } from "@/router/my-router";
import {
  QCard,
  QCardSection,
  QCardActions,
  QItem,
  QItemSection,
  QAvatar,
  QIcon,
  QBtn,
  QItemLabel
} from 'quasar';

const props = defineProps({
  src: String,
  title: String,
  description: String,
  star: Number,
  id: Number,
  owner_id: String,
  modify_time: String,
  comment_count: Number,
  isStarred: {
    type: Boolean,
    default: false
  },
  showMessage: {
    type: Boolean,
    default() {
      return true
    }
  },
  owner: {
    type: Object,
    default() {
      return {
        name: "",
        avatar: "",
      }
    }
  }
})

const modify_time = computed(() => {
  return formatDateTime(props.modify_time, true)
})

const emit = defineEmits(['onClickStar', 'onClickMoreActions', 'onClickItem', 'onClickComment'])

const onClickStar = () => {
  emit('onClickStar', props.id)
}

const onClickMore = () => {
  emit('onClickMoreActions', props.id)
}

const onClickMessage = () => {
  emit('onClickComment', props.id)
}

const avatarAlter = computed(() => {
  return props.owner?.name ? props.owner.name : ''
})

const avatarSrc = computed(() => {
  if (!props.owner.avatar) {
    return '/images/logo.png'
  }
  const url = props.owner.avatar.startsWith('http')
    ? props.owner.avatar
    : imageBaseUrl + props.owner.avatar
  return url
})

const imageSrc = computed(() => {
  if (!props.src) {
    console.warn('No image src provided for card', props.id)
    return '/images/logo.png'
  }
  // 如果已经是完整URL，直接返回
  if (props.src.startsWith('http')) {
    return props.src
  }
  // 否则拼接 base URL
  const fullUrl = imageBaseUrl + props.src
  return fullUrl
})

onMounted(() => {
})

function onImageError(e) {
  console.error('Image load failed:', e.target.src)
  e.target.src = '/images/logo.png'
}
</script>

<template>
  <q-card class="my-card" flat bordered>
    <!-- 封面图片 -->
    <div class="image-container cursor-pointer" @click="gotoShowArticle(props.id)">
      <img
        :src="imageSrc"
        :alt="props.title"
        class="card-image"
        loading="eager"
      />
    </div>

    <!-- 卡片内容 -->
    <q-card-section class="q-pb-sm">
      <div class="text-h6 text-weight-medium line-clamp-2 cursor-pointer" @click="gotoShowArticle(props.id)">
        {{ props.title }}
      </div>
      <div v-if="props.description" class="text-caption text-grey-7 q-mt-xs line-clamp-2">
        {{ props.description }}
      </div>
    </q-card-section>

    <!-- 作者信息 -->
    <q-card-section class="q-pt-none q-pb-sm">
      <q-item clickable v-ripple @click="gotoUserArticles(props.owner_id)" class="q-pa-none">
        <q-item-section avatar>
          <q-avatar size="32px">
            <img :src="avatarSrc" :alt="avatarAlter" @error="onImageError">
          </q-avatar>
        </q-item-section>
        <q-item-section>
          <q-item-label class="text-subtitle2 text-weight-medium">{{ props.owner.name }}</q-item-label>
          <q-item-label caption>{{ modify_time }}</q-item-label>
        </q-item-section>
      </q-item>
    </q-card-section>

    <!-- 操作按钮 -->
        <!-- 操作按钮 -->
    <q-card-actions v-if="props.showMessage" align="around" class="q-pa-sm border-top">
      <q-btn
        flat
        dense
        no-caps
        @click="onClickStar"
        class="action-btn"
      >
        <q-icon
          :name="props.isStarred ? 'thumb_up' : 'thumb_up_off_alt'"
          size="sm"
          :color="props.isStarred ? 'primary' : 'grey-7'"
        />
        <span class="q-ml-xs" :class="props.isStarred ? 'text-primary text-weight-medium' : 'text-grey-7'">{{ props.star || 0 }}</span>
      </q-btn>

      <q-btn
        flat
        dense
        no-caps
        @click="onClickMessage"
        class="action-btn"
      >
        <q-icon name="chat_bubble_outline" size="sm" color="grey-7" />
        <span class="q-ml-xs text-grey-7">{{ props.comment_count || 0 }}</span>
      </q-btn>

      <q-btn
        flat
        dense
        no-caps
        @click="onClickMore"
        class="action-btn"
      >
        <q-icon name="more_horiz" size="sm" color="grey-7" />
      </q-btn>
    </q-card-actions>

  </q-card>
</template>

<style scoped>
.my-card {
  width: 100%;
  transition: all 0.3s ease;
  border-radius: 8px;
  overflow: hidden;
  background-color: white;
}

.my-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transform: translateY(-2px);
}

.image-container {
  position: relative;
  width: 100%;
  padding-top: 56.25%; /* 16:9 比例 */
  overflow: hidden;
  background-color: #f0f0f0;
}

.card-image {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.cursor-pointer {
  cursor: pointer;
}

.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-overflow: ellipsis;
}

.border-top {
  border-top: 1px solid #e0e0e0;
}

.action-btn {
  min-width: 80px;
  justify-content: center;
}

.action-btn:hover {
  background-color: rgba(0, 0, 0, 0.04);
}
</style>