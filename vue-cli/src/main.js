import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { Quasar, Notify, Dialog, Loading, LocalStorage, Ripple } from 'quasar'
import ArcoVue from '@arco-design/web-vue'
import piniaPluginPersistedState from 'pinia-plugin-persistedstate'
import App from './App.vue'
import router from '@/router/my-router'
import quasarUserOptions from './quasar-user-options'
import { setQuasarNotify } from './utils/showMessages'
import '@arco-design/web-vue/dist/arco.css'


const pinia = createPinia()
pinia.use(piniaPluginPersistedState)

const app = createApp(App)

app.use(pinia)
app.use(router)
app.use(Quasar, {
  plugins: {
    Notify,
    Dialog,
    Loading,
    LocalStorage
  },
  config: {
    notify: {
      position: 'top',
      timeout: 2000
    },
    loading: {}
  },
  ...quasarUserOptions
})

setQuasarNotify(Notify.create)

// 手动注册常用的 Quasar 组件为全局组件
import * as QuasarComponents from 'quasar'

// 需要注册的组件名称列表
const componentNames = [
  'QToolbar',
  'QToolbarTitle',
  'QBtn',
  'QIcon',
  'QList',
  'QItem',
  'QItemSection',
  'QItemLabel',
  'QAvatar',
  'QInput',
  'QCard',
  'QCardSection',
  'QCardActions',
  'QPullToRefresh',
  'QSpinnerDots',
  'QInfiniteScroll',
  'QImg',
  'QForm',
  'QPage',
  'QLayout',
  'QSeparator',
  'QExpansionItem',
  'QChip',
  'QBadge',
  'QTabs',
  'QTab',
  'QRouteTab',
  'QTabPanels',
  'QTabPanel',
  'QToggle',
  'QCheckbox',
  'QRadio',
  'QSelect',
  'QDialog',
  'QTooltip',
  'QBanner',
  'QCircularProgress',
  'QLinearProgress',
  'QSkeleton',
  'QSpace',
  'QSplitter',
  'QStepper',
  'QStep',
  'QTimeline',
  'QTimelineEntry',
  'QTree',
  'QTable',
  'QTd',
  'QTh',
  'QTr',
  'QMenu',
  'QBreadcrumbs',
  'QBreadcrumbsEl',
  'QPagination',
  'QRange',
  'QSlider',
  'QRating',
  'QDate',
  'QTime',
  'QFile',
  'QKnob',
  'QField',
  'QCarousel',
  'QCarouselSlide',
  'QCarouselControl',
  'QVideo',
  'QChatMessage',
  'QInnerLoading',
  'QNoSsr',
  'QResizeObserver',
  'QScrollObserver'
]

// 安全地注册组件
componentNames.forEach(name => {
  const component = QuasarComponents[name]
  if (component && component.name) {
    app.component(name, component)
  } else {
    console.warn(`Quasar component ${name} not found or invalid`)
  }
})

app.directive('ripple', Ripple)
app.use(ArcoVue)

app.mount('#app')
