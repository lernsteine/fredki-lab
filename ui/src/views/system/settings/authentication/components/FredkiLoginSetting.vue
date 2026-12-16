<script setup lang="ts">
import { onActivated, reactive, ref } from 'vue'
import { pick } from 'lodash'
import { useI18n } from 'vue-i18n'
import type { LoginAuthSettingPayload } from '@/api/types'
import AuthSettingApi from '@/api/admin/system/settings/auth-setting'
import { MsgSuccess } from '@/utils/message'
import perm from '@/permission'

/**
 * FredKI: Anmeldeeinstellungen der Community-Version – nur Captcha und Kontosperre.
 * Gespeichert über apps/fredki_auth (gleiche Schnittstelle wie mit Lizenz).
 */
defineOptions({ name: 'FredkiLoginSetting' })
const { t } = useI18n({ useScope: 'global' })
const loading = ref(false)
const loginSettingFields = ['max_attempts', 'failed_attempts', 'lock_time'] as const
const form = reactive<Pick<LoginAuthSettingPayload, (typeof loginSettingFields)[number]>>({
  max_attempts: 5,
  failed_attempts: 5,
  lock_time: 10,
})

function loadSetting() {
  loading.value = true
  return AuthSettingApi.getLoginSetting()
    .then((setting) => {
      Object.assign(form, pick(setting, loginSettingFields))
    })
    .finally(() => {
      loading.value = false
    })
}

/* 登录次数不为0 */
function normalizeNonZeroNumber(value: number | undefined) {
  return value === undefined || value === 0 ? 1 : value
}

function submit() {
  loading.value = true
  AuthSettingApi.putLoginSetting({
    login_methods: ['LOCAL'],
    default_value: 'LOCAL',
    ...pick(form, loginSettingFields),
  })
    .then(() => MsgSuccess(t('common.messages.saveSuccess')))
    .finally(() => {
      loading.value = false
    })
}

onActivated(() => {
  loadSetting()
})
</script>

<template>
  <el-form v-loading="loading" class="max-w-200" :model="form" label-position="top" require-asterisk-position="right" @submit.prevent>
    <el-form-item :label="t('auth.loginSettings.captcha.label')" required>
      <div class="w-full mk-gray-card-lg">
        <div class="flex-align-center gap-2">
          <span>{{ t('auth.loginSettings.failurePrefix') }}</span>
          <el-input-number
            v-model="form.max_attempts"
            class="w-40!"
            :max="10"
            :min="-1"
            :step="1"
            :value-on-clear="-1"
            @change="form.max_attempts = normalizeNonZeroNumber($event)"
          />
          <span>{{ t('auth.loginSettings.captcha.failureSuffix', form.max_attempts) }}</span>
          <span class="text-N500">({{ t('auth.loginSettings.captcha.disabledHint') }})</span>
        </div>
        <div class="flex-align-center gap-2 mt-4">
          <span>{{ t('auth.loginSettings.failurePrefix') }}</span>
          <el-input-number
            v-model="form.failed_attempts"
            class="w-40!"
            :max="10"
            :min="-1"
            :step="1"
            :value-on-clear="-1"
            @change="form.failed_attempts = normalizeNonZeroNumber($event)"
          />
          <span>{{ t('auth.loginSettings.lockout.failureSuffix', form.failed_attempts) }}</span>
          <span>{{ t('auth.loginSettings.lockout.durationPrefix') }}</span>
          <el-input-number
            class="w-40!"
            v-model="form.lock_time"
            :min="1"
            :step="1"
            :value-on-clear="1"
            @change="form.lock_time = normalizeNonZeroNumber($event)"
          />
          <span>{{ t('common.schedule.units.minutes') }}</span>
        </div>
      </div>
    </el-form-item>
    <!-- 保存 -->
    <el-button v-if="perm.system.loginAuth.edit()" class="mt-4" type="primary" @click="submit">{{ t('common.actions.save') }}</el-button>
  </el-form>
</template>
