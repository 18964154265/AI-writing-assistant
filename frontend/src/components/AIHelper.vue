<template>

  <!-- 搜索范围按钮 -->
  <el-button type="success" icon="Search" @click="showCollectionDialog = true">
    指定数据集
  </el-button>

  <!-- 搜索范围选择弹窗 -->
  <el-dialog title="选择参考文献范围" v-model="showCollectionDialog" width="30%">
    <el-select v-model="selectedCollection" placeholder="请选择文献集合">
      <el-option v-for="collection in collections" :key="collection" :label="collection" :value="collection" />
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
        <el-button type="primary" icon="Upload" @click="uploadDialogVisible = true" plain block>
          上传论文
        </el-button>
        <el-button type="info" @click="saveConversation" plain block>
          新对话
        </el-button>
      </div>

      <div class="mt-6">
        <div class="text-sm font-bold mb-2">历史对话</div>
        <div v-for="item in historyList" :key="item.id" class="cursor-pointer text-gray-700 hover:text-blue-600 mb-1"
          @click="loadHistory(item.id)">
          {{ item.preview }}
        </div>
      </div>


    </el-aside>

    <!--弹窗-->
    <el-dialog title="上传论文" v-model="uploadDialogVisible" width="30%">
      <el-upload class="upload-demo" drag action="#" :http-request="customUpload" multiple>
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

     
      <SectionItem
        v-for="(section, index) in sections" 
        :key="index"
        :section="section"
        :depth="0"
        :index="index"
        @add-sibling="addSiblingSection"
        @add-child="addChildSection"
        @send-feedback="sendFeedback"
        @delete-section="deleteSection"
      />

    </el-main>
  </el-container>
</template>

<script setup>
import { ref, reactive, onMounted} from 'vue'
import { Document, Packer, Paragraph, HeadingLevel, TextRun } from 'docx'
import { saveAs } from 'file-saver'
import axios from 'axios'
import { ElButton, ElDialog, ElContainer, ElAside, ElMain, ElInput, ElMessage } from 'element-plus'
import 'element-plus/dist/index.css'
import SectionItem from './SectionItem.vue'

let isComposing = false
const uploadDialogVisible = ref(false)
const messages = ref([])


const search = ref('')
const docTitle = ref('')
const sections = ref([
  {
    title: '章节标题',
    content: '',
    renderedContent: '',
    generating: false,
    isTypingEffect: false,
    subSections: [],
  },
])

const deleteSection = (sectionToDelete) => {
  const recursiveDelete = (sections) => {
    const index = sections.findIndex(section => section === sectionToDelete)
    if (index !== -1) {
      sections.splice(index, 1) // 删除章节
      return true
    }
    for (const section of sections) {
      if (recursiveDelete(section.subSections)) {
        return true
      }
    }
    return false
  }

  if (recursiveDelete(sections.value)) {
    ElMessage.success(`章节 "${sectionToDelete.title}" 已删除`)
  } else {
    ElMessage.error('删除章节失败')
  }
}

const getSectionDepth = (section, depth = 0, sectionsList = sections.value) => {
  for (const item of sectionsList) {
    if (item === section) {
      return depth
    }
    const foundDepth = getSectionDepth(section, depth + 1, item.subSections)
    if (foundDepth !== -1) {
      return foundDepth
    }
  }
  return -1 // 未找到章节
}

// 查找章节的父级章节
const findParentSection = (section, parent = null, sectionsList = sections.value) => {
  for (const item of sectionsList) {
    if (item === section) {
      console.log(`找到父章节：${parent ? parent.title : '顶层章节'}`)
      return parent || { subSections: sections.value }
    }
    if (item.subSections && item.subSections.length > 0) {
      const found = findParentSection(section, item, item.subSections)
      if (found) return found
    }
  }
  console.warn(`未找到父章节，当前章节：${section.title}`)
  return null
}

const addSiblingSection = (section) => {
  const parent = findParentSection(section)
  if (!parent) {
    console.warn('未找到父章节，无法添加同级章节')
    return
  }

  const index = parent.subSections.indexOf(section)
  if (index === -1) {
    console.warn('未找到当前章节在父章节中的索引')
    return
  }

  parent.subSections.splice(index + 1, 0, {
    title: '',
    content: '',
    renderedContent: '',
    generating: false,
    isTypingEffect: false,
    subSections: [],
  })

  console.log(`添加同级章节成功，当前章节层级：${getSectionDepth(section)}`)
}

const addChildSection = (section) => {
  console.log(`接收到添加子章节事件，当前章节：${section.title}`)
  section.subSections.push({
    title: '',
    content: '',
    renderedContent: '',
    generating: false,
    isTypingEffect: false,
    subSections: [],
  })

  const depth = getSectionDepth(section) + 1
  console.log(`添加子章节成功，当前章节层级：${depth}`)
}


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
  border: 1px solid #dcdfe6;
  /* 添加边框 */
  border-radius: 4px;
  padding: 8px;
  background-color: #f9f9f9;
}

</style>
