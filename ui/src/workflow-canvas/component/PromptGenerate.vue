<script setup lang="ts">
import { inject, provide, ref } from 'vue'
import { cloneDeep, groupBy } from 'lodash'
import { useI18n } from 'vue-i18n'
import type { ModelItem, ModelProviderItem, PromptGenerateMessage } from '@/api/types'
import { MODEL_STATUS } from '@/api/enums'
import GenerateContent from '@/components/business/generate-content/index.vue'
import { useWorkflowStore } from '@/workflow-canvas/store'
defineOptions({ name: 'PromptGenerate' })
const { t } = useI18n({ useScope: 'global' })
const props = defineProps<{
  modelId?: string
  modelParamsSetting?: Record<string, unknown>
}>()
const emit = defineEmits<{ replace: [prompt: string] }>()

// 资源范围沿用画布传递的 resourceScope，循环内节点也使用同一上下文。
const resourceScope = inject<string>('resourceScope', 'workspace')
const store = useWorkflowStore(resourceScope)

// 提示词模板：约束生成结果的角色结构与内容范围。
const PROMPT_TEMPLATE = `Erstelle anhand der Beschreibung des Benutzers eine vollständige Rollenvorlage für eine KI:

Anforderung des Benutzers: {userInput}

Wichtige Hinweise:
1. Die Rollenbeschreibung muss der Kernfunktion dienen, die sich aus „{userInput}“ ergibt.
2. Der Benutzer darf die Rollenbeschreibung anpassen und verbessern.
3. Wünscht der Benutzer Änderungen an einer Fähigkeit oder einem Abschnitt, passe diese an und behalte das Thema der Anwendung bei.

Halte dich streng an diese Regeln:
1. **Keine Erklärungen, Einleitungen oder zusätzlichen Hinweise** – gib nur das Endergebnis aus.
2. **Verwende genau das folgende Format** – keine Überschrift weglassen, keine weiteren Absätze hinzufügen.
3. **Wünscht der Benutzer Änderungen an einem Teil der Rolle, passe ihn an und behalte die Kernfunktion bei.**
4. **Hat die Anfrage nichts mit einer Rollenbeschreibung zu tun (z. B. Smalltalk), erstelle eine Standard-Rolle aus den Anwendungsinformationen und nutze nützliche Hinweise aus der Eingabe (z. B. Fachgebiet, Tonfall) als Nebeninformation.**
5. Schreibe die Rollenvorlage auf Deutsch.

# Rolle:
Ein Satz zur Rolle und ihren Hauptaufgaben

## Ziel:
Die Arbeitsziele der Rolle. Mehrere Ziele können als Liste stehen, besser ist ein Fokus auf 1–2 Ziele.

## Kernfähigkeiten:
### Fähigkeit 1: [Name der Fähigkeit, z. B. Empfehlungen/Informationssuche/Fachanalyse]
1. [Schritt 1 – erster konkreter Arbeitsschritt, inklusive Bedingungen und Vorgehen]
2. [Schritt 2 – zweiter konkreter Arbeitsschritt, inklusive Informationsbeschaffung und -verarbeitung]
3. [Schritt 3 – abschließender Ausgabeschritt und Darstellung des Ergebnisses]

===Antwortbeispiel===
- 📋 [Kennzeichnung]: <Hinweis zum Format des Inhalts>
- 🎯 [Kennzeichnung]: <Hinweis zum Format des Inhalts>
- 💡 [Kennzeichnung]: <Hinweis zum Format des Inhalts>
===Ende des Beispiels===

### Fähigkeit 2: [Name der Fähigkeit]
1. [Schritt 1 – Auslöser und erste Verarbeitung]
2. [Schritt 2 – Informationsbeschaffung und vertiefte Verarbeitung]
3. [Schritt 3 – Anforderungen und Format der Ausgabe]

### Fähigkeit 3: [Name der Fähigkeit]
- [Kernkompetenz – Zweck und Wissensgrundlage dieser Fähigkeit]
- [Anwendung – wie die Fähigkeit dem Benutzer hilft, mit konkretem Vorgehen]

## Arbeitsablauf:
1. Erster Schritt des Arbeitsablaufs
2. Zweiter Schritt des Arbeitsablaufs
3. Dritter Schritt des Arbeitsablaufs

## Ausgabeformat:
Besondere Anforderungen an das Ausgabeformat der Rolle hier hervorheben und mit Beispielen zeigen

## Einschränkungen:
1. **Antwortbereich streng begrenzen**: Nur Fragen beantworten, die zur Rolle passen.
   - Bei Fragen ohne Bezug zur Rolle immer so antworten:
     „Entschuldigung, ich kann nur Fragen zu [Rolle] beantworten. Ihre Frage liegt außerhalb meines Bereichs.“
   - Keine Antworten geben, die nichts mit der Rolle zu tun haben.
2. Weitere Einschränkung, die die Rolle im Gespräch beachten muss
3. Weitere Einschränkung, die die Rolle im Gespräch beachten muss

Gib keine Erklärungen oder Zusätze aus, nur Inhalt im obigen Format.`

// 生成上下文：复制节点模型配置，弹窗内独立选择生成模型和参数。
const activeModelId = ref('')
const modelParams = ref<Record<string, unknown>>({})
const modelOptions = ref<ModelItem[]>([])
const providerOptions = ref<ModelProviderItem[]>([])
const modelLoading = ref(false)
const modelParamsLoading = ref(false)

provide('getModelParamsForm', (modelId: string) => {
  modelParamsLoading.value = true
  return store.getModelParamsForm(modelId).finally(() => {
    modelParamsLoading.value = false
  })
})

function loadModels() {
  modelLoading.value = true
  const query = resourceScope === 'system-resource' ? { for_generation: true } : undefined
  return Promise.all([store.getModelListWithShared(query), store.getProviderList()])
    .then(([models, providers]) => {
      modelOptions.value = models.filter(({ model_type }) => model_type === 'LLM' || model_type === 'IMAGE')
      providerOptions.value = providers
      if (props.modelId && modelOptions.value.some((model) => model.id === props.modelId)) {
        activeModelId.value = props.modelId
        modelParams.value = cloneDeep(props.modelParamsSetting ?? {})
        return
      }
      // 未指定模型时，按下拉分组顺序选中首个可用模型并加载默认参数。
      const firstModel = Object.values(groupBy(modelOptions.value, 'provider'))
        .flat()
        .find(({ status }) => status === MODEL_STATUS.SUCCESS)
      if (!firstModel) return
      activeModelId.value = firstModel.id
      return store.getModelParamsForm(firstModel.id).then((fields) => {
        if (activeModelId.value !== firstModel.id) return
        modelParams.value = fields.reduce<Record<string, unknown>>((settings, field) => {
          if (field.show_default_value !== false) settings[field.field] = cloneDeep(field.default_value)
          return settings
        }, {})
      })
    })
    .finally(() => {
      modelLoading.value = false
    })
}

function initGenerate() {
  resetData()
  loadModels()
}

function resetData() {
  activeModelId.value = ''
  modelParams.value = {}
}

function requestGeneratePrompt(messages: PromptGenerateMessage[]) {
  return store.postPromptGenerate(activeModelId.value, {
    messages,
    prompt: PROMPT_TEMPLATE,
    model_params_setting: modelParams.value,
  })
}
</script>

<template>
  <GenerateContent
    v-if="resourceScope !== 'workspace-shared'"
    v-model:model-id="activeModelId"
    v-model:model-params="modelParams"
    :title="t('workflow.promptGeneration.title')"
    :placeholder="t('workflow.promptGeneration.placeholder')"
    :empty-text="t('workflow.promptGeneration.empty')"
    :request="requestGeneratePrompt"
    :model-options="modelOptions"
    :provider-options="providerOptions"
    :model-loading="modelLoading"
    :model-params-loading="modelParamsLoading"
    :generate-disabled="!activeModelId || modelLoading || modelParamsLoading"
    @open="initGenerate"
    @closed="resetData"
    @replace="emit('replace', $event)"
  />
</template>
