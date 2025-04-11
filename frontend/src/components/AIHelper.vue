<template>
  <el-container class="h-screen">
    <!-- 左侧导航栏 -->
    <el-aside width="250px" class="border-r px-4 py-2">
      <el-input placeholder="搜索文档标题" v-model="search" clearable size="small" class="mb-3" />
      <div v-for="(doc, index) in documents" :key="index" class="mb-1">
        <div class="font-bold text-blue-600 cursor-pointer" @click="toggleChapters(index)">
          {{ index + 1 }}. {{ doc.title }}
        </div>
        <div v-if="doc.showChapters" class="ml-4 text-gray-600">
          <div v-for="(chapter, idx) in doc.chapters" :key="idx" class="cursor-pointer hover:underline">
            {{ chapter }}
          </div>
        </div>
      </div>
    </el-aside>

    <!-- 右侧主区域 -->
    <el-main class="p-6 overflow-auto">
      <div class="flex items-center mb-4 gap-4">
        <el-input placeholder="文档标题" v-model="docTitle" class="w-1/2" />
        <el-button type="primary" @click="exportDoc">导出为 Word 文档</el-button>
      </div>

      <div
          v-for="(section, index) in sections"
          :key="index"
          class="border p-4 rounded-md shadow-sm mb-4"
      >
        <div class="text-gray-500 text-sm mb-2">章节标题</div>
        <el-input v-model="section.title" placeholder="章节标题" class="mb-2" />

        <div
            class="border rounded p-2 min-h-[100px]"
            contenteditable="true"
            @input="onContentInput($event, index)"
            :innerHTML="section.renderedContent"
        ></div>

        <div class="text-right mt-2">
          <el-button type="primary" plain size="small" @click="sendFeedback(index)" :loading="section.generating">反馈</el-button>
        </div>
      </div>

      <el-button type="success" icon="Plus" @click="addSection">添加章节</el-button>
    </el-main>
  </el-container>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Document, Packer, Paragraph, HeadingLevel, TextRun } from 'docx'
import { saveAs } from 'file-saver'

const search = ref('')
const docTitle = ref('')
const sections = ref([{ title: '', content: '', renderedContent: '', generating: false }])

const documents = ref([
  {
    title: '文档标题1',
    showChapters: false,
    chapters: ['章节1', '章节2'],
  },
])

const toggleChapters = (index) => {
  documents.value[index].showChapters = !documents.value[index].showChapters
}

const addSection = () => {
  sections.value.push({ title: '', content: '', renderedContent: '', generating: false })
}

const onContentInput = (e, index) => {
  sections.value[index].renderedContent = e.target.innerHTML
}

const sendFeedback = async (index) => {
  const section = sections.value[index]
  const userMessage = section.title + '\n' + stripHTML(section.renderedContent || '')

  const messages = [
    { role: 'user', content: userMessage }
  ]

  section.generating = true

  try {
    const response = await fetch('/api/feedback/stream', {
      method: 'POST',
      body: JSON.stringify({ messages }),
      headers: { 'Content-Type': 'application/json' },
    })

    const reader = response.body.getReader()
    const decoder = new TextDecoder('utf-8')
    let result = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      const chunk = decoder.decode(value, { stream: true })
      const lines = chunk.split('\n').filter(line => line.trim().startsWith('data: '))

      for (const line of lines) {
        const dataStr = line.replace('data: ', '')
        if (dataStr === '[DONE]') continue

        const data = JSON.parse(dataStr)
        const token = data.choices?.[0]?.delta?.content || ''
        await typewriterEffect(index, token)
        result += token
      }
    }
  } catch (e) {
    console.error(e)
    ElMessage.error('反馈请求失败')
  } finally {
    sections.value[index].generating = false
  }
}

const typewriterEffect = async (index, text) => {
  const section = sections.value[index]
  const container = document.createElement('span')
  container.style.color = 'blue'
  container.contentEditable = 'true'

  // 插入到结尾
  const div = document.querySelectorAll('[contenteditable="true"]')[index]
  div.appendChild(container)

  for (let i = 0; i < text.length; i++) {
    container.innerHTML += text[i]
    await new Promise(resolve => setTimeout(resolve, 20)) // 打字机延迟
  }

  // 更新 renderedContent 用于导出
  section.renderedContent = div.innerHTML
}

const stripHTML = (html) => {
  const div = document.createElement('div')
  div.innerHTML = html
  return div.textContent || div.innerText || ''
}

const exportDoc = async () => {
  if (!docTitle.value) {
    ElMessage.warning("请先输入文档标题")
    return
  }

  const children = [
    new Paragraph({ text: docTitle.value, heading: HeadingLevel.TITLE })
  ]

  sections.value.forEach((section, idx) => {
    if (section.title || section.renderedContent) {
      children.push(
          new Paragraph({
            text: `${idx + 1}. ${section.title}`,
            heading: HeadingLevel.HEADING_2,
          }),
          new Paragraph({
            children: [new TextRun(stripHTML(section.renderedContent || ''))],
          })
      )
    }
  })

  const doc = new Document({ sections: [{ properties: {}, children }] })
  try {
    const blob = await Packer.toBlob(doc)
    saveAs(blob, `${docTitle.value}.docx`)
  } catch (e) {
    console.error("导出失败", e)
    ElMessage.error("导出失败，请查看控制台")
  }
}
</script>

<style scoped>
/* 可选美化内容框 */
[contenteditable="true"] {
  outline: none;
  white-space: pre-wrap;
  word-wrap: break-word;
}
</style>
