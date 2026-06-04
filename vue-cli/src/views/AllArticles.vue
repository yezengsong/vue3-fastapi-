<script setup lang="js">
import {computed, onActivated, ref, watch, nextTick, onDeactivated, onMounted} from "vue";
import MyCard from "@/components/MyCard.vue";
import { apiGetAllItemsRefresh, apiToggleItemStar, apiGetMyStarredItemIds} from "@/utils/apiUtils";
import { useCounterStore } from "@/store/counter-store";
import { storeToRefs } from "pinia";
import { gotoShowComment, gotoShowArticle } from "@/router/my-router";
import { useScrollPos } from "@/utils/scrollUtils";
import { imageBaseUrl } from "@/store/basic-data";
import {
  QInput,
  QBtn,
  QCard,
  QCardSection,
  QCardActions,
  QIcon,
  QSpinnerDots,
  QCarousel,
  QCarouselSlide,
  QCarouselControl,
  QAvatar,
} from 'quasar';

const counterStore = useCounterStore()
const { articleCounter } = storeToRefs(counterStore)
const hasMore = ref(true)
const currentPage = ref(0)
const PAGE_SIZE = 10
const allLoadedItems = ref([])
const userStarredItems = ref(new Set())
const starredItemsLoaded = ref(false)
const q = computed(() => {
  let offset = 0
  return `skip=${offset}&limit=${PAGE_SIZE*(currentPage.value+1)}`
})
const searchVal = ref('')
const searchValCommit = ref('')
const scrollContainer = ref(null)
let scrollListenerAdded = false
const isPulling = ref(false)
const pullDistance = ref(0)
const PULL_THRESHOLD = 80
const recommendedArticles = ref([])
const isLoadingRecommended = ref(false)
const slide = ref(0)

const currentSlideIndex = computed(() => {
  const index = recommendedArticles.value.findIndex(article => article.id === slide.value)
  return index >= 0 ? index + 1 : 1
})

const isSearching = computed(() => {
  return searchVal.value && searchVal.value.trim() !== ''
})

const { list, error, isLoading } = apiGetAllItemsRefresh(articleCounter, q, searchVal)

// 在数据加载后启用位置记忆
watch(list, async (newList) => {

  if (newList && newList.length > 0) {
    // 如果是初次加载或者分页增加，合并数据
    if (newList.length > allLoadedItems.value.length) {
      // 去重并合并
      const newItems = newList.filter(item =>
        !allLoadedItems.value.find(existing => existing.id === item.id)
      )

      if (newItems.length > 0) {
        allLoadedItems.value = [...allLoadedItems.value, ...newItems]

        // 如果还没有加载过点赞状态，则加载
        if (!starredItemsLoaded.value) {
          await loadUserStarredItems()
        }

        // 如果没有在搜索状态，且推荐文章为空，使用新加载的数据更新推荐
        if (!isSearching.value && recommendedArticles.value.length === 0 && !isLoadingRecommended.value) {
          useFallbackRecommendations()
        }
      }
    } else if (newList.length <= PAGE_SIZE) {
      // 如果返回的数据很少，说明是刷新，直接替换
      allLoadedItems.value = [...newList]

      // 刷新时重新加载点赞状态
      await loadUserStarredItems()

      // 如果没有在搜索状态，刷新推荐文章
      if (!isSearching.value && !isLoadingRecommended.value) {
        useFallbackRecommendations()
      }
    }
  } else if (newList && newList.length === 0) {
    // 如果列表为空（可能是搜索结果无数据）
    allLoadedItems.value = []

    // 如果没有在搜索，清空推荐文章
    if (!isSearching.value) {
      recommendedArticles.value = []
    }
  }

  // 判断是否还有更多数据
  if(newList && newList.length < PAGE_SIZE*(currentPage.value+1)){
    hasMore.value = false
  }else {
    hasMore.value = true
  }
}, { immediate: true })

// 启用位置记忆功能
useScrollPos(scrollContainer)

// 使用计算属性来获取当前应该显示的列表
const displayList = computed(() => {
  return allLoadedItems.value
})

function isItemStarred(itemId) {
  return userStarredItems.value.has(itemId)
}

function clearFun(){
  searchValCommit.value = searchVal.value
  refreshFun()
}
function searchFun(){
  searchValCommit.value = searchVal.value
  refreshFun()
}

// 监听搜索状态变化，当从搜索变为非搜索时重新加载推荐文章
watch(isSearching, (newValue, oldValue) => {
  if (oldValue && !newValue) {
    // 从搜索状态变为非搜索状态，重新加载推荐文章
    nextTick(() => {
      loadRecommendedArticles()
    })
  }
})

watch(searchValCommit, (newVal) => {
  if (!newVal || newVal.trim() === '') {
    nextTick(() => {
      loadRecommendedArticles()
    })
  }
})

async function clickStar(id) {
  const article = allLoadedItems.value.find(item => item.id === id)
  if (!article) {
    console.error('Article not found:', id)
    return
  }

  const wasStarred = userStarredItems.value.has(id)

  try {
    let data = await apiToggleItemStar(id)
    if (data) {
      const isNowStarred = data.starred

      if (isNowStarred && !wasStarred) {
        article.star = (article.star || 0) + 1
        userStarredItems.value.add(id)
      } else if (!isNowStarred && wasStarred) {
        article.star = Math.max((article.star || 0) - 1, 0)
        userStarredItems.value.delete(id)
      } else {
        console.warn('Star state mismatch for article', id)
      }
    }
  } catch (error) {
    console.error('Failed to toggle star:', error)
  }
}

onMounted(() => {
  // 始终设置滚动监听，用于自动加载更多
  nextTick(() => {
    setupAutoRefreshScroll()
    setupPullToRefresh()
  })
  // 加载推荐文章
  loadRecommendedArticles()
})

onActivated(() => {

  // 检查是否有已加载的数据
  const hasExistingData = allLoadedItems.value.length > 0

  if (hasExistingData) {
    // 如果有数据，说明是从其他页面返回，不刷新，只恢复位置

    // 确保点赞状态已加载
    if (!starredItemsLoaded.value) {
      loadUserStarredItems()
    }
  } else {
    // 如果没有数据，说明是首次加载或主动刷新
    refreshFun()
  }

  // 如果推荐文章为空，则加载
  if (recommendedArticles.value.length === 0 && !isLoadingRecommended.value) {
    loadRecommendedArticles()
  }

  // 始终设置滚动监听，用于自动加载更多
  nextTick(() => {
    setupAutoRefreshScroll()
    setupPullToRefresh()
  })
})

onDeactivated(() => {
  // 移除滚动监听（用于自动加载更多）
  removeScrollListener()
})

function refreshFun() {
  // 重置所有状态
  currentPage.value = 0
  hasMore.value = true
  allLoadedItems.value = []
  starredItemsLoaded.value = false

  // 立即重置滚动位置到顶部
  nextTick(() => {
    if (scrollContainer.value) {
      scrollContainer.value.scrollTop = 0
    }
  })

  // 触发数据重新加载
  counterStore.incrementArticleCounter()
}

// 加载更多函数
function loadMore() {
  if (!hasMore.value || isLoading.value) {
    return
  }
  currentPage.value++
}

// 下拉刷新处理函数
async function onRefresh(done) {
  // 调用刷新函数
  refreshFun()

  // 等待数据加载完成
  setTimeout(() => {
    done()
  }, 1500)
}

// 原生下拉刷新处理
let touchStartY = 0
let isRefreshing = false

function handleTouchStart(e) {
  if (scrollContainer.value && scrollContainer.value.scrollTop === 0) {
    touchStartY = e.touches[0].clientY
    isPulling.value = true
  }
}

function handleTouchMove(e) {
  if (!isPulling.value || isRefreshing) return

  const touchY = e.touches[0].clientY
  const distance = touchY - touchStartY

  if (distance > 0 && distance < 200) {
    pullDistance.value = distance
    e.preventDefault()
  }
}

async function handleTouchEnd() {
  if (!isPulling.value || isRefreshing) {
    isPulling.value = false
    pullDistance.value = 0
    return
  }

  if (pullDistance.value > PULL_THRESHOLD) {
    isRefreshing = true

    await onRefresh(() => {
      isRefreshing = false
      isPulling.value = false
      pullDistance.value = 0
    })
  } else {
    isPulling.value = false
    pullDistance.value = 0
  }
}

// 设置自动刷新的滚动监听
function setupAutoRefreshScroll() {
  if (!scrollContainer.value) {
    console.warn('scrollContainer is not ready')
    return
  }

  if (scrollListenerAdded) {
    return
  }

  // 直接在 scrollContainer 上添加监听
  scrollContainer.value.addEventListener('scroll', handleScroll, { passive: true })
  scrollListenerAdded = true

}

// 设置原生下拉刷新
function setupPullToRefresh() {
  if (!scrollContainer.value) {
    console.warn('scrollContainer is not ready for pull to refresh')
    return
  }

  scrollContainer.value.addEventListener('touchstart', handleTouchStart, { passive: true })
  scrollContainer.value.addEventListener('touchmove', handleTouchMove, { passive: false })
  scrollContainer.value.addEventListener('touchend', handleTouchEnd, { passive: true })

}

// 移除滚动监听
function removeScrollListener() {
  if (scrollContainer.value && scrollListenerAdded) {
    scrollContainer.value.removeEventListener('scroll', handleScroll)
    scrollListenerAdded = false

  }
}

// 处理滚动事件（用于自动加载更多）
let isNearBottom = false
let lastScrollTop = 0
let loadingLock = false

function handleScroll() {
  // 如果没有更多数据或正在加载，不处理
  if (!hasMore.value || isLoading.value || loadingLock) {
    return
  }

  if (!scrollContainer.value) {
    return
  }

  const scrollTop = scrollContainer.value.scrollTop
  const scrollHeight = scrollContainer.value.scrollHeight
  const clientHeight = scrollContainer.value.clientHeight

  // 计算距离底部的距离
  const distanceToBottom = scrollHeight - scrollTop - clientHeight

  // 计算是否接近底部（距离底部 200px 以内）
  const isAtBottom = distanceToBottom < 200

  // 检测向下滚动且到达底部
  if (scrollTop > lastScrollTop && isAtBottom && !isNearBottom) {
    loadingLock = true
    loadMore()
    isNearBottom = true

    // 解锁，防止过于频繁的加载
    setTimeout(() => {
      loadingLock = false
    }, 1500)
  }

  // 重置标记
  if (!isAtBottom) {
    isNearBottom = false
  }

  lastScrollTop = scrollTop
}

// 加载用户点赞的文章ID列表
async function loadUserStarredItems() {
  if (starredItemsLoaded.value) {
    return
  }

  try {
    const starredIds = await apiGetMyStarredItemIds()
    userStarredItems.value = new Set(starredIds)
    starredItemsLoaded.value = true
  } catch (error) {
    console.error('Failed to load starred items:', error)
  }
}

async function loadRecommendedArticles() {
  isLoadingRecommended.value = true
  try {

    // 直接使用当前已加载的文章中点赞数最高的5篇作为推荐
    if (allLoadedItems.value.length > 0) {
      const sorted = [...allLoadedItems.value].sort((a, b) => {
        const starDiff = (b.star || 0) - (a.star || 0)
        if (starDiff !== 0) return starDiff
        // 如果点赞数相同，按时间排序（假设created_at字段存在）
        return new Date(b.created_at || b.create_time || 0) - new Date(a.created_at || a.create_time || 0)
      })
      recommendedArticles.value = sorted.slice(0, 5)
      if (recommendedArticles.value.length > 0) {
        slide.value = recommendedArticles.value[0].id
      }
    } else {
      recommendedArticles.value = []
    }
  } catch (error) {
    console.error('❌ Failed to load recommended articles:', error)
    recommendedArticles.value = []
  } finally {
    isLoadingRecommended.value = false
  }
}

function useFallbackRecommendations() {
  if (allLoadedItems.value.length > 0) {
    const sorted = [...allLoadedItems.value].sort((a, b) => {
      const starDiff = (b.star || 0) - (a.star || 0)
      if (starDiff !== 0) return starDiff
      // 如果点赞数相同，按时间排序（假设created_at字段存在）
      return new Date(b.created_at || b.create_time || 0) - new Date(a.created_at || a.create_time || 0)
    })
    recommendedArticles.value = sorted.slice(0, 5)
    if (recommendedArticles.value.length > 0) {
      slide.value = recommendedArticles.value[0].id
    }
  } else {
    recommendedArticles.value = []
  }
}

function gotoArticle(articleId) {
  gotoShowArticle(articleId)
}

function getImageUrl(src) {
  if (!src) return '/images/logo.png'
  if (src.startsWith('http')) return src
  return imageBaseUrl + src
}

function getAvatarUrl(avatar) {
  if (!avatar) return '/images/logo.png'
  if (avatar.startsWith('http')) return avatar
  return imageBaseUrl + avatar
}

function handleImageError(e) {
  console.error('Carousel image load failed:', e.target.src)
  e.target.src = '/images/logo.png'
}

</script>

<template>
  <div class="articles-container" ref="scrollContainer">
    <!-- 下拉刷新指示器 -->
    <div
      v-show="pullDistance > 0"
      class="pull-refresh-indicator"
      :style="{ top: `${60 + pullDistance}px` }"
    >
      <q-spinner-dots v-if="isRefreshing" color="primary" size="30px" />
      <q-icon v-else :name="pullDistance > PULL_THRESHOLD ? 'arrow_downward' : 'arrow_upward'"
              color="primary" size="24px" />
      <span class="q-ml-sm">{{ pullDistance > PULL_THRESHOLD ? '释放刷新' : '下拉刷新' }}</span>
    </div>

    <div>
      <!-- 搜索栏 -->
      <div class="sticky-header">
        <div class="content-center">
          <q-input
            v-model="searchVal"
            outlined
            dense
            placeholder="搜索文章"
            clearable
            @clear="clearFun"
            @keyup.enter="searchFun"
            class="bg-white"
          >
            <template #prepend>
              <q-icon name="search" color="grey-6" />
            </template>
            <template #append>
              <q-btn
                round
                flat
                dense
                icon="search"
                color="primary"
                @click="searchFun"
              />
            </template>
          </q-input>
        </div>
      </div>

      <!-- 推荐文章轮播图 -->
      <div v-if="!isSearching" class="recommendation-section">
        <div class="content-center">
          <div class="section-title">
            <q-icon name="star" color="amber" size="20px" />
            <span class="q-ml-xs">热门推荐</span>
          </div>

          <div v-if="isLoadingRecommended" class="loading-recommended">
            <q-spinner-dots color="primary" size="40px" />
            <div class="q-ml-sm text-grey-7">加载推荐...</div>
          </div>

          <div v-else-if="recommendedArticles.length === 0" class="no-recommendations">
            <q-icon name="info" color="grey-5" size="40px" />
            <div class="text-subtitle1 text-grey-6 q-mt-sm">暂无推荐文章</div>
          </div>

          <q-carousel
            v-else
            v-model="slide"
            transition-prev="slide-right"
            transition-next="slide-left"
            swipeable
            animated
            control-color="primary"
            navigation
            padding
            arrows
            infinite
            autoplay
            :autoplay-interval="1500"
            height="400px"
            class="rounded-borders shadow-1 bg-white"
          >
            <q-carousel-slide
              v-for="article in recommendedArticles"
              :key="article.id"
              :name="article.id"
              class="column no-wrap flex-center cursor-pointer"
              @click="gotoArticle(article.id)"
            >
              <!-- 文章封面图 -->
              <div v-if="article.src" class="carousel-image-container q-mb-sm">
                <img
                  :src="getImageUrl(article.src)"
                  :alt="article.title"
                  class="carousel-image"
                  @error="handleImageError"
                />
              </div>

              <!-- 文章标题 -->
              <div class="carousel-title text-h6 text-center q-mb-sm">
                {{ article.title }}
              </div>

              <!-- 点赞数和作者信息 -->
              <div class="row items-center justify-center q-gutter-md">
                <div class="row items-center">
                  <q-icon name="star" color="amber" size="18px" />
                  <span class="q-ml-xs text-subtitle2">{{ article.star || 0 }}</span>
                </div>
                <div v-if="article.owner" class="row items-center">
                  <q-avatar size="20px" class="q-mr-xs">
                    <img :src="getAvatarUrl(article.owner.avatar)" :alt="article.owner.name" />
                  </q-avatar>
                  <span class="text-subtitle2">{{ article.owner.name || '未知作者' }}</span>
                </div>
                <div v-else class="row items-center">
                  <q-icon name="person" color="grey-7" size="18px" />
                  <span class="q-ml-xs text-subtitle2">未知作者</span>
                </div>
              </div>
            </q-carousel-slide>

            <template #control>
              <q-carousel-control
                position="bottom-right"
                :offset="[10, 10]"
                class="text-white rounded-borders q-pa-sm"
                style="background: rgba(0, 0, 0, 0.3)"
              >
                <div class="text-caption">
                  {{ currentSlideIndex }} / {{ recommendedArticles.length }}
                </div>
              </q-carousel-control>
            </template>
          </q-carousel>
        </div>
      </div>

      <!-- 错误状态 -->
      <div v-if="error" class="content-center state-wrapper">
        <q-card class="error-card" flat bordered>
          <q-card-section class="text-center">
            <q-icon name="error_outline" size="64px" color="negative" />
            <div class="text-h6 q-mt-md">加载失败</div>
            <div class="text-subtitle2 text-grey-7 q-mt-sm">{{ error }}</div>
          </q-card-section>
          <q-card-actions align="center">
            <q-btn
              color="primary"
              label="重试"
              icon="refresh"
              :loading="isLoading"
              @click="refreshFun"
              unelevated
            />
          </q-card-actions>
        </q-card>
      </div>

      <!-- 文章列表 -->
      <div v-if="displayList && displayList.length > 0" class="content-center list-wrapper">
        <div class="cards-container">
          <MyCard
            v-for="item in displayList"
            :key="item.id"
            v-bind="item"
            :is-starred="isItemStarred(item.id)"
            @onClickStar="(id)=>clickStar(id)"
            @onClickComment="gotoShowComment(item.id)"
          />

          <!-- 加载中提示 -->
          <div v-if="isLoading && hasMore" class="loading-indicator">
            <q-spinner-dots color="primary" size="40px" />
            <div class="q-ml-sm text-grey-7">加载中...</div>
          </div>

          <!-- 没有更多了 -->
          <div v-if="!hasMore" class="no-more-text">
            <q-icon name="check_circle" size="20px" color="positive" />
            <span class="q-ml-xs">没有更多了</span>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-else-if="!error && !isLoading" class="content-center state-wrapper">
        <div class="empty-state">
          <q-icon name="article" size="80px" color="grey-4" />
          <div class="text-h6 text-grey-6 q-mt-md">暂无文章</div>
          <div class="text-subtitle2 text-grey-5 q-mt-xs">快来发布第一篇文章吧</div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.articles-container {
  min-height: 100vh;
  background-color: #f5f5f5;
  overflow-y: auto;
  height: 100vh;
  /* 添加底部内边距，避免被底部导航栏遮挡 */
  padding-bottom: 60px;
  /* 平滑滚动行为 */
  scroll-behavior: auto;
  /* 确保可以触发下拉刷新 */
  overscroll-behavior-y: contain;
  position: relative;
}

.pull-refresh-indicator {
  position: fixed;
  top: 60px;
  left: 0;
  right: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 12px 24px;
  background: white;
  border-radius: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.15);
  z-index: 9999;
  font-size: 14px;
  color: #1976d2;
  min-width: 140px;
  width: fit-content;
  margin: 0 auto;
}

/* 确保 q-pull-to-refresh 正常工作 */
:deep(.q-pull-to-refresh__puller) {
  transition: transform 0.3s ease;
}

.sticky-header {
  position: sticky;
  top: 0;
  z-index: 1000;
  background-color: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.recommendation-section {
  padding: 16px 0;
  background-color: #f5f5f5;
}

.section-title {
  display: flex;
  align-items: center;
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
  padding: 0 4px;
}

.loading-recommended {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  gap: 8px;
  background: white;
  border-radius: 8px;
}

.no-recommendations {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  background: white;
  border-radius: 8px;
  min-height: 120px;
}

.carousel-image-container {
  width: 100%;
  max-width: 500px;
  height: 200px;
  overflow: hidden;
  border-radius: 8px;
  background-color: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 12px;
}

.carousel-image {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}

.carousel-title {
  width: 100%;
  text-align: center;
  font-size: 18px;
  line-height: 1.6;
  word-wrap: break-word;
  word-break: break-word;
  white-space: normal;
  padding: 0 12px;
  margin-bottom: 12px;
}

.content-center {
  max-width: 800px;
  margin: 0 auto;
  padding: 16px;
}

.list-wrapper {
  padding-top: 8px;
}

.cards-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
  gap: 16px;
  padding-bottom: 24px;
}

.state-wrapper {
  min-height: calc(100vh - 80px);
  display: flex;
  align-items: flex-start;
  justify-content: center;
}

.error-card {
  width: 100%;
  max-width: 500px;
  margin-top: 40px;
  border-radius: 12px;
}

.loading-indicator {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  gap: 8px;
}

.no-more-text {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  color: #999;
  font-size: 14px;
  gap: 6px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  text-align: center;
  width: 100%;
}

/* 响应式调整 */
@media (max-width: 900px) {
  .content-center {
    max-width: 100%;
  }
}

@media (max-width: 600px) {
  .content-center {
    padding: 12px;
  }

  .cards-container {
    gap: 12px;
  }

  .empty-state {
    padding: 60px 16px;
  }
}
</style>
