<template>

  <!-- 搜索范围按钮 -->
  <el-button type="success" icon="Search" @click="showCollectionDialog = true">
    指定数据集
  </el-button>

  <!-- 搜索范围选择弹窗 -->
  <el-dialog title="选择参考文献范围" v-model="showCollectionDialog" width="30%">
    <el-select v-model="selectedCollection" placeholder="请选择文献集合">
      <el-option
          v-for="collection in collections"
          :key="collection"
          :label="collection"
          :value="collection"
      />
    </el-select>
    <template #footer>
      <el-button @click="showCollectionDialog = false">取消</el-button>
      <el-button type="primary" @click="applyCollection">确定</el-button>
    </template>
  </el-dialog>

  <el-container class="h-screen">
    <!-- 左侧导航栏 -->
    <el-aside width="250px" class="border-r px-4 py-2">
      <div>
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
      </div>
      <!--下半-->
      <div class="flex gap-2 mt-4">
        <el-button type="primary" icon="Upload" @click="uploadDialogVisible=true" plain block>
          上传论文
        </el-button>
        <el-button type="info" @click="saveConversation" plain block>
          新对话
        </el-button>
      </div>

      <div class="mt-6">
        <div class="text-sm font-bold mb-2">历史对话</div>
        <div
            v-for="item in historyList"
            :key="item.id"
            class="cursor-pointer text-gray-700 hover:text-blue-600 mb-1"
            @click="loadHistory(item.id)"
        >
          {{ item.preview }}
        </div>
      </div>


    </el-aside>

    <!--弹窗-->
    <el-dialog title="上传论文" v-model="uploadDialogVisible" width="30%">
      <el-upload
          class="upload-demo"
          drag
          action="#"
          :http-request="customUpload"
          multiple
      >
        <i class="el-icon-upload"></i>
        <div class="el-upload__text">将文件拖拽到此处，或 <em>点击上传</em></div>
        <div class="el-upload__tip" slot="tip">支持 PDF/Word/文本文件</div>
      </el-upload>
      <template #footer>
        <el-button @click="uploadDialogVisible = false">取消</el-button>
      </template>
    </el-dialog>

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

       <!--章节内容-->
        <div
            class="border rounded p-2 min-h-[100px]"
            :contenteditable="!section.isTypingEffect" 
            :ref="el => contentRefs[index] = el"
            @compositionstart="onCompositionStart"
            @compositionend="(e) => onCompositionEnd(e, index)"
            @input="(e) => onContentInput(e, index)"
            @focus="onContentFocus(index)" 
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
import { ref, reactive, onMounted } from 'vue'
import { Document, Packer, Paragraph, HeadingLevel, TextRun } from 'docx'
import { saveAs } from 'file-saver'
import axios from 'axios'
import { ElButton, ElDialog, ElContainer, ElAside, ElMain, ElInput, ElMessage } from 'element-plus'
import 'element-plus/dist/index.css'


let isComposing = false

const onCompositionStart = () => {
  isComposing = true
}

const onCompositionEnd = (e, index) => {
  isComposing = false
  onContentInput(e, index)
}


const search = ref('')
const docTitle = ref('')
const sections = ref([{ title: '', content: '', renderedContent: '', generating: false, isTypingEffect: false }])

const onContentFocus = (index) => {
  sections.value[index].isTypingEffect = false
}
const uploadDialogVisible = ref(false)
const messages = ref([])

//应用collection
const applyCollection = async () => {
  if (!selectedCollection.value) {
    ElMessage.warning('请先选择文献集合');
    return;
  }

  try {
    // 用 FormData 构造 form 请求
    const formData = new FormData();
    formData.append('name', selectedCollection.value);

    const response = await axios.post('/api/apply_collection', formData);

    ElMessage.success('集合应用成功');
    showCollectionDialog.value = false;

    // 可选：触发事件（如果你定义了 emits）
    // emit('collection-changed', selectedCollection.value);
  } catch (error) {
    ElMessage.error('应用集合失败: ' + (error.response?.data?.detail || error.message));
    console.error('Error applying collection:', error);
  }
};



//选择collection
const showCollectionDialog = ref(false)
const collections = ref([])
const selectedCollection = ref('')

const fetchCollections = async () => {
  try {
    const res = await axios.get('/api/collections')
    collections.value = res.data
  } catch (e) {
    ElMessage.error('获取文献集合失败')
  }
}
fetchCollections()
//显示当前激活collection
onMounted(async () => {
  await fetchCollections()

  try {
    const res = await axios.get('/api/get_current_collection')
    selectedCollection.value = res.data.current_collection
  } catch (e) {
    console.warn('无当前活跃 collection')
  }
})


const historyList = ref([])
//加载历史记录
const fetchHistories = async () => {
  try {
    const res = await axios.get(`/api/history/list?essay_id=${essayId.value}`)
    historyList.value = res.data.map(item => ({
      id: item.id,
      preview: item.text.slice(0, 20) + '...',
      text: item.text,
    }))
  } catch (e) {
    console.error('获取历史记录失败', e)
  }
}

const loadHistory = async (id) => {
  const history = historyList.value.find(h => h.id === id)
  if (!history) return

  const blocks = history.text.split(/\n{2,}/)
  sections.value = blocks.map(block => {
    const [title, ...rest] = block.split('\n')
    return {
      title,
      content: '',
      renderedContent: rest.join('\n'),
      generating: false,
    }
  })
}

//保存对话
const essayId = ref(1) // 当前编辑的论文 ID，需动态设置


const saveConversation = async () => {
  const combinedText = sections.value.map(
    section => `${section.title}\n${stripHTML(section.renderedContent || '')}`
  ).join('\n\n')

  try {
    // 调用后端接口保存对话
    const response = await axios.post('/api/save_conversation', {
      messages: messages.value, // 保存对话上下文
      essay: combinedText, // 保存章节内容
    })

    ElMessage.success('新对话已保存')

    // 清空输入框和对话上下文
    sections.value = [{ title: '', content: '', renderedContent: '', generating: false }]
    messages.value = []
    fetchHistories() // 刷新历史记录
  } catch (e) {
    console.error(e)
    ElMessage.error('保存失败')
  }
}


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

//渲染输入内容
const onContentInput = (e, index) => {
  if (isComposing) return

  const div = e.target

  // 👉 1. 记录光标位置
  const caretPos = saveCaret(div)

  // 👉 2. 克隆后去掉 AI span，再保存内容
  const clone = div.cloneNode(true)
  clone.querySelectorAll('span[ai]').forEach(span => span.remove())

  sections.value[index].renderedContent = div.innerHTML
  sections.value[index].content = clone.innerHTML

  // 👉 3. 恢复光标
  restoreCaret(div, caretPos)
}


const sendFeedback = async (index) => {
  const section = sections.value[index]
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
              await typewriterEffect(index, token)
              result += token
            }
          } catch (e) {
            console.error('解析错误:', e)
          }
        }
      }
    }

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

//防止光标移到开头
// 保存光标位置
const saveCaret = (el) => {
  const selection = window.getSelection()
  if (!selection || selection.rangeCount === 0) return null

  const range = selection.getRangeAt(0)
  const preSelectionRange = range.cloneRange()
  preSelectionRange.selectNodeContents(el)
  preSelectionRange.setEnd(range.startContainer, range.startOffset)

  const start = preSelectionRange.toString().length
  return start
}

// 恢复光标位置
const restoreCaret = (el, pos) => {
  const selection = window.getSelection()
  if (!selection) return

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
  }
}


//打字特效
const typewriterEffect = async (index, text) => {
  const section = sections.value[index]
  const div = contentRefs[index]

  const container = document.createElement('span')
  container.style.color = 'blue'
  container.contentEditable = 'false'
  container.setAttribute('ai', 'true')

  div.appendChild(container)

  for (let i = 0; i < text.length; i++) {
    container.innerHTML += text[i]
    await new Promise(resolve => setTimeout(resolve, 20))
  }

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

//上传函数
const customUpload = async (options) => {
  const formData = new FormData()
  formData.append('file', options.file)

  // 加上选中的 collection 信息
  if (selectedCollection.value) {
    formData.append('collection', selectedCollection.value)
  }

  try {
    const response = await axios.post('/api/upload/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    ElMessage.success(`上传成功：${response.data.message}`)
    uploadDialogVisible.value = false
  } catch (error) {
    ElMessage.error('上传失败，请重试')
  }
}

</script>

<style scoped>
/* 美化章节框 */
[contenteditable="true"] {
  outline: none;
  white-space: pre-wrap;
  word-wrap: break-word;
  border: 1px solid #dcdfe6; /* 添加边框 */
  border-radius: 4px;
  padding: 8px;
  background-color: #f9f9f9;
}
</style>
