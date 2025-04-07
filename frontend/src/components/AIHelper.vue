<script setup lang="ts">
import { ref } from 'vue';

const prompt = ref('');
const generatedText = ref('');
const loading = ref(false);

const generateText = async () => {
  if (!prompt.value.trim()) return;
  loading.value = true;

  // 这里可以替换成 API 请求，暂时用模拟数据
  setTimeout(() => {
    generatedText.value = `AI 生成的文本: ${prompt.value}...`;
    loading.value = false;
  }, 1500);
};

const clearText = () => {
  prompt.value = '';
  generatedText.value = '';
};
</script>

<template>
  <div class="ai-writer">
    <h2>AI 写作助手</h2>
    <el-input
        v-model="prompt"
        placeholder="请输入写作提示..."
        clearable
    />
    <div class="buttons">
      <el-button type="primary" @click="generateText" :loading="loading">生成文本</el-button>
      <el-button type="danger" @click="clearText">清空</el-button>
    </div>
    <el-card v-if="generatedText" class="output">
      <p>{{ generatedText }}</p>
    </el-card>
  </div>
</template>

<style scoped>
.ai-writer {
  max-width: 600px;
  margin: auto;
  text-align: center;
}
.buttons {
  margin-top: 10px;
  display: flex;
  justify-content: center;
  gap: 10px;
}
.output {
  margin-top: 20px;
  text-align: left;
  padding: 15px;
}
</style>
