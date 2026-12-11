<script setup lang="ts">
import { computed } from 'vue'
import 'dayjs/locale/zh-cn'
import 'dayjs/locale/zh-tw'
import 'dayjs/locale/de'
import 'dayjs/locale/sv'
import { RouterView } from 'vue-router'
import en from 'element-plus/es/locale/lang/en'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import zhTw from 'element-plus/es/locale/lang/zh-tw'
import de from 'element-plus/es/locale/lang/de'
import sv from 'element-plus/es/locale/lang/sv'
import { useI18n } from 'vue-i18n'
import { TOOLTIP_SHOW_DELAY } from '@/components/global/mk-tooltip/constants'
import { normalizeLocale } from '@/locales/config'

const { locale } = useI18n({ useScope: 'global' })
// FredKI: de-DE und sv-SE kommen als Sprachpakete (fredki-locales) hinzu
const elementLocales: Record<string, typeof zhCn> = { 'zh-CN': zhCn, 'en-US': en, 'zh-Hant': zhTw, 'de-DE': de, 'sv-SE': sv }
const elementLocale = computed(() => elementLocales[normalizeLocale(locale.value)] ?? en)

const tableConfig = { tooltipOptions: { showAfter: TOOLTIP_SHOW_DELAY } }
</script>

<template>
  <el-config-provider :table="tableConfig" :locale="elementLocale">
    <RouterView />
  </el-config-provider>
</template>
