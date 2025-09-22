<template>
  <div :style="{ marginLeft: `${props.index * 15}px` }" class="mb-4 border p-4 rounded-md shadow-sm">
    <!-- 字体样式选择器 -->
    <div class="mb-2">
      <el-select v-model="section.fontStyle" placeholder="选择字体样式" size="small" @change="applyFontStyle">
        <el-option label="默认" value="default"></el-option>
        <el-option label="加粗" value="bold"></el-option>
        <el-option label="斜体" value="italic"></el-option>
        <el-option label="下划线" value="underline"></el-option>
      </el-select>
    </div>

    <!-- 章节标题 -->
    <el-input v-model="section.title" placeholder="章节标题" class="mb-2" />

    <!-- 章节内容 -->
    <div
      class="border rounded p-2 min-h-[100px]"
      :contenteditable="!section.isTypingEffect"
      :ref="el => contentRefs[props.index] = el"
      @compositionstart="onCompositionStart"
      @compositionend="onCompositionEnd"
      @input="onContentInput"
      @focus="onContentFocus"
      :style="contentStyle"
      :innerHTML="section.renderedContent"
    ></div>

    <!-- 操作按钮 -->
    <div class="mt-2 flex gap-2">
      <el-button type="success" plain size="small" @click="handleAddSibling">
        添加同级章节
      </el-button>
      <el-button type="primary" plain size="small" @click="handleAddChild">
        添加子章节
      </el-button>
      <el-button
        type="warning"
        plain
        size="small"
        :loading="section.generating"
        @click="sendFeedback"
      >
        反馈
      </el-button>
      <el-button
        type="danger"
        plain
        size="small"
        @click="handleDeleteSection"
      >
        删除章节
      </el-button>
    </div>

    <!-- 子章节 -->
    <SectionItem
      v-for="(subSection, subIndex) in section.subSections"
      :key="subIndex"
      :section="subSection"
      :index="subIndex"
      @add-sibling="$emit('add-sibling', subSection)"
      @add-child="$emit('add-child', subSection)"
      @send-feedback="$emit('send-feedback', subSection)"
      @delete-section="$emit('delete-section', subSection)"
    />
  </div>
</template>

<script setup>
import { ref,reactive,toRef } from 'vue'
import { ElButton, ElDialog, ElContainer, ElAside, ElMain, ElInput, ElMessage } from 'element-plus'

const handleDeleteSection = () => {
  console.log(`尝试删除章节，当前章节：${section.title}, 当前层级：${props.depth}`)
  emit('delete-section', section) // 传递当前章节数据
}

const contentStyle = computed(() => {
  switch (section.fontStyle) {
    case 'bold':
      return { fontWeight: 'bold' }
    case 'italic':
      return { fontStyle: 'italic' }
    case 'underline':
      return { textDecoration: 'underline' }
    default:
      return {}
  }
})



const typewriterEffect = async (text) => {
  if (!text || typeof text !== 'string') {
    console.error('typewriterEffect: 无效的文本参数', text)
    return
  }

  const div = contentRefs[props.index] // 使用 props.index 获取 DOM 引用
  if (!div) {
    console.error(`contentRefs[${props.index}] 未定义，无法执行打字特效`)
    return
  }

  const container = document.createElement('span')
  container.style.color = 'blue'
  container.contentEditable = 'false'
  container.setAttribute('ai', 'true')

  div.appendChild(container)

  for (let i = 0; i < text.length; i++) {
    container.innerHTML += text[i]
    await new Promise(resolve => setTimeout(resolve, 20)) // 模拟打字效果
  }

  section.renderedContent = div.innerHTML
}
const props = defineProps({
  section: {
    type: Object,
    required: true, // 确保传递章节对象
  },
  depth: {
    type: Number,
    required: true, // 确保传递章节深度
  },
  index: {
    type: Number,
    required: true, // 确保传递章节索引
  },
})

const section = reactive(props.section)
const messages = ref([])
let isComposing = false
const emit = defineEmits(['add-sibling', 'add-child', 'send-feedback', 'delete-section'])

const stripHTML = (html) => {
  const div = document.createElement('div')
  div.innerHTML = html
  return div.textContent || div.innerText || ''
}

const sendFeedback = async () => {
  const userMessage = section.title + '\n' + stripHTML(section.renderedContent || '')

  // 将用户输入的副本追加到对话上下文
  messages.value.push({ role: 'user', content: userMessage }) // 存储字符串副本

  section.generating = true
  section.isTypingEffect = true // 开始打字特效

  try {
    const response = await fetch('/api/feedback/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        messages: [...messages.value], // 发送完整的对话上下文
      }),
    })

    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`)

    const reader = response.body.getReader()
    const decoder = new TextDecoder('utf-8')
    let result = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      const chunk = decoder.decode(value)
      const lines = chunk.split('\n')

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const dataStr = line.substring(6).trim()
          if (dataStr === '[DONE]') continue

          try {
            const data = JSON.parse(dataStr)
            const token = data.choices?.[0]?.delta?.content || ''
            if (token) {
              await typewriterEffect(token) // 确保 token 是有效的字符串
              result += token
            }
          } catch (e) {
            console.error('解析错误:', e)
          }
        }
      }
    }

    section.renderedContent += '<br><br>' + result

    // 将模型输出追加到对话上下文
    messages.value.push({ role: 'assistant', content: result })
  } catch (e) {
    console.error('请求失败:', e)
    ElMessage.error(`反馈请求失败: ${e.message}`)
  } finally {
    section.generating = false
    section.isTypingEffect = false
  }
}

const contentRefs = reactive([])

const saveCaret = (el) => {
  const selection = window.getSelection()
  if (!selection || selection.rangeCount === 0) {
    console.warn('无法保存光标位置：selection 或 rangeCount 无效')
    return null
  }

  const range = selection.getRangeAt(0)
  const preSelectionRange = range.cloneRange()
  preSelectionRange.selectNodeContents(el)
  preSelectionRange.setEnd(range.startContainer, range.startOffset)

  const start = preSelectionRange.toString().length
  console.log(`保存光标位置：${start}`)
  return start
}

// 恢复光标位置
const restoreCaret = (el, pos) => {
  const selection = window.getSelection()
  if (!selection) {
    console.warn('无法恢复光标位置：selection 无效')
    return
  }

  const range = document.createRange()
  let charIndex = 0, nodeStack = [el], node, foundStart = false

  while ((node = nodeStack.pop()) && !foundStart) {
    if (node.nodeType === 3) {
      const nextCharIndex = charIndex + node.length
      if (!foundStart && pos >= charIndex && pos <= nextCharIndex) {
        range.setStart(node, pos - charIndex)
        range.collapse(true)
        foundStart = true
      }
      charIndex = nextCharIndex
    } else {
      let i = node.childNodes.length
      while (i--) {
        nodeStack.push(node.childNodes[i])
      }
    }
  }

  if (foundStart) {
    selection.removeAllRanges()
    selection.addRange(range)
    console.log(`恢复光标位置：${pos}`)
  } else {
    console.warn('未找到光标位置')
  }
}
let inputTimeout = null

const onContentInput = (e) => {
  if (isComposing) return

  clearTimeout(inputTimeout)
  inputTimeout = setTimeout(() => {
    const div = e.target

    // 保存光标位置
    const caretPos = saveCaret(div)

    // 克隆后去掉 AI span，再保存内容
    const clone = div.cloneNode(true)
    clone.querySelectorAll('span[ai]').forEach(span => span.remove())

    const newContent = clone.innerHTML
    const newRenderedContent = div.innerHTML

    // 仅在内容发生变化时更新
    if (section.content !== newContent) {
      section.content = newContent
    }
    if (section.renderedContent !== newRenderedContent) {
      section.renderedContent = newRenderedContent
    }

    // 恢复光标位置
    restoreCaret(div, caretPos)
  }, 6000) // 防抖延迟 300ms
}

const onCompositionEnd = (e) => {
  isComposing = false
  onContentInput(e)
}

const onContentFocus = () => {
  section.isTypingEffect = false
}

const onCompositionStart = () => {
  isComposing = true
  section.isTypingEffect = false // 确保输入时打字特效被禁用
}


const handleAddSibling = () => {
  console.log(`尝试添加同级章节，当前章节：${section.title}, 当前层级：${props.depth}`)
  emit('add-sibling', section) // 传递当前章节数据
}

const handleAddChild = () => {
  console.log(`尝试添加子章节，当前章节：${section.title}, 当前层级：${props.depth}`)
  emit('add-child', section) // 传递当前章节数据
}
</script>

<style scoped>
/* 子章节缩进样式 */
[contenteditable="true"] {
  outline: none;
  white-space: pre-wrap;
  word-wrap: break-word;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  padding: 8px;
  background-color: #f9f9f9;
}

.mb-4 {
  margin-bottom: 16px;
}

.ml-4 {
  margin-left: 16px;
}
</style>
