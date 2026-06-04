
import 'quasar/dist/quasar.css'
import '@quasar/extras/material-icons/material-icons.css'
import '@quasar/extras/material-icons-outlined/material-icons-outlined.css'

export default {
  config: {
    brand: {
      primary: '#1976D2',
      secondary: '#26A69A',
      accent: '#9C27B0',
      dark: '#1D1D1D',
      positive: '#21BA45',
      negative: '#C10015',
      info: '#31CCEC',
      warning: '#F2C037'
    }
  },
  plugins: {
  },
  components: {
    QToolbar: true,
    QToolbarTitle: true,
    QBtn: true,
    QIcon: true,
    QList: true,
    QItem: true,
    QItemSection: true,
    QItemLabel: true,
    QAvatar: true,
    QInput: true,
    QCard: true,
    QCardSection: true,
    QCardActions: true,
    QPullToRefresh: true,
    QSpinnerDots: true,
    QInfiniteScroll: true
  },
  directives: {
    Ripple: true
  }
}