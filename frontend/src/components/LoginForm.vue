<script setup lang="ts">

import {reactive, ref} from 'vue'
import type {FormInstance, FormRules} from 'element-plus'
import {useRouter} from 'vue-router'
import {useUserstore} from '@/store/user'
import axios from 'axios'

const userStore=useUserstore()
const router = useRouter()

const ruleFormRef = ref<FormInstance>()

const ruleForm = reactive({
  userName: '',
  password: ''
})


const checkUserName = (rule: any, value: any, callback: any) => {
  if (value === '') {
    return callback(new Error('请输入用户名'))
  } else {
    callback()
  }
}

const checkPassword = (rule: any, value: any, callback: any) => {
  if (value === '') {
    callback(new Error('请输入密码'))
  } else {
    callback()
  }
}

const rules = reactive<FormRules<typeof ruleForm>>({
  userName: [{validator: checkUserName, trigger: 'blur'}],
  password: [{validator: checkPassword, trigger: 'blur'}],
})
import {LoginApi} from "@/request/api";
import {ElMessage} from 'element-plus'

const submitForm = async (formEl: FormInstance | undefined) => {
  if (!formEl) return;

  try {
    // 1. 表单验证
    const valid = await formEl.validate();
    if (!valid) {
      ElMessage.error('请输入用户名和密码');
      return;
    }

    // 2. 调用登录API
    const res = await LoginApi({
      username: ruleForm.userName,
      password: ruleForm.password
    });

    // 3. 处理登录成功
    if (res.access_token) {
      ElMessage.success('登录成功');
      console.log(res.access_token)

      // 存储Token到本地存储和Pinia
      localStorage.setItem('access_token', res.access_token);
      userStore.token = res.access_token;
      userStore.userName = ruleForm.userName;

      // 设置axios全局授权头
      axios.defaults.headers.common['Authorization'] = `Bearer ${res.access_token}`;

      // 跳转到主页
      await router.push({
        name: 'IndexMain',
        params: { userName: ruleForm.userName }
      });
    } else {
      throw new Error('未获取到Token');
    }
  } catch (error: any) {
    console.error('登录失败:', error);

    // 更精确的错误提示
    if (error.response?.status === 401) {
      ElMessage.error('用户名或密码错误');
    } else {
      ElMessage.error(`登录失败: ${error.message || '未知错误'}`);
    }

    // 清空可能存储的旧Token
    userStore.token = '';
    localStorage.removeItem('access_token');
  }
}

function jumpToRegister() {
  router.push('/register')
}

</script>

<template>
  <el-form
      ref="ruleFormRef"
      :model="ruleForm"
      :rules="rules"
      style="max-width: 600px"
      label-width="auto"
      class="demo-ruleForm"
  >

    <el-form-item label="用户名" prop="userName">
      <el-input v-model="ruleForm.userName" type="text" autocomplete="off"/>
    </el-form-item>

    <el-form-item label="密码" prop="password">
      <el-input v-model="ruleForm.password" type="password" autocomplete="off"/>
    </el-form-item>

    <el-form-item>
      <el-button type="primary" @click="submitForm(ruleFormRef)"
      >登录
      </el-button
      >
      <el-button type="success" @click="jumpToRegister()"
      >注册
      </el-button
      >
    </el-form-item>

  </el-form>
</template>

<style scoped>

</style>