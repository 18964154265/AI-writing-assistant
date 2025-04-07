<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage, ElDialog, ElButton, ElInput } from 'element-plus';
import { SearchApi, FetchSearchHistoryApi } from '@/request/api';
import axios from 'axios';

const router = useRouter();
const searchQuery = ref('');
const suggestions = ref<string[]>([]);
const searchHistory = ref<string[]>([]);

// 上传论文相关数据
const uploadDialogVisible = ref(true); // 用于控制弹出框显示
const arxivId = ref('');

// 获取历史搜索记录
const fetchSearchHistory = async () => {
  try {
    searchHistory.value = await FetchSearchHistoryApi();
  } catch (error) {
    console.error('获取搜索历史失败', error);
  }
};

// 处理搜索
const handleSearch = async () => {
  if (!searchQuery.value) return;
  try {
    await SearchApi(searchQuery.value);
    router.push({ path: '/search-results', query: { q: searchQuery.value } });
  } catch (error) {
    ElMessage.error('搜索失败，请重试');
  }
};

// 自动补全逻辑（模拟后端接口请求）
const fetchSuggestions = async (query: string) => {
  if (!query) return;
  try {
    suggestions.value = await SearchApi(query);
  } catch (error) {
    console.error('获取搜索建议失败', error);
  }
};

// 上传论文
const uploadPaper = async () => {
  if (!arxivId.value) {
    ElMessage.error('请输入 arXiv 论文编号');
    return;
  }

  try {
    // 发送上传请求
    const response = await axios.post('/api/upload_paper/', {
      url: `https://arxiv.org/pdf/${arxivId.value}.pdf`,  // 根据arxiv ID生成下载链接
      title: arxivId.value  // 使用 arXiv ID 作为标题
    });
    console.log("发送上传请求：", {
      url: `https://arxiv.org/pdf/${arxivId.value}.pdf`,
      title: arxivId.value
    });

    ElMessage.success('论文上传成功！');
    uploadDialogVisible.value = false;  // 关闭对话框
  } catch (error: any) {
    console.error("上传失败：", error?.response?.data || error);
    ElMessage.error(error?.response?.data?.detail || '论文上传失败，请稍后再试！');
  }

};

onMounted(() => {
  fetchSearchHistory();
});
</script>

<template>
  <div class="search-container">
    <!-- 搜索栏 -->
    <el-autocomplete
        v-model="searchQuery"
        :fetch-suggestions="fetchSuggestions"
        placeholder="搜索文章..."
        @select="handleSearch"
    />
    <el-button type="primary" @click="handleSearch">搜索</el-button>

    <!-- 上传论文按钮 -->
    <el-button type="success" @click="uploadDialogVisible = true">上传论文</el-button>

    <!-- 上传论文对话框 -->

    <el-dialog
        title="上传论文"
        v-model="uploadDialogVisible"
        width="30%"
        @close="arxivId = ''"
    >
      <el-input
          v-model="arxivId"
          placeholder="请输入 arXiv 论文编号"
      ></el-input>
      <span slot="footer" class="dialog-footer">
    <el-button @click="uploadDialogVisible = false">取消</el-button>
    <el-button type="primary" @click="uploadPaper">上传</el-button>
  </span>
    </el-dialog>

    <!-- 搜索历史 -->
    <div v-if="searchHistory.length" class="search-history">
      <h3>历史搜索</h3>
      <ul>
        <li v-for="item in searchHistory" :key="item" @click="searchQuery = item; handleSearch()">{{ item }}</li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.search-container {
  max-width: 600px;
  margin: auto;
  display: flex;
  gap: 10px;
}

.search-history {
  margin-top: 20px;
}

.search-history ul {
  list-style: none;
  padding: 0;
}

.search-history li {
  cursor: pointer;
  color: blue;
  text-decoration: underline;
}
</style>
