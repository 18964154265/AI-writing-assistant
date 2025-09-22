用户手册

## 本文档用于说明部署方式

### 一. 部署准备

Windows 10或 11

python3.12环境，conda管理

nodejs解释器

mysql数据库

### 二. 部署方式

创建一个mysql数据库，设置数据库名字和密码，将其替换backend/database.py中的user：password以及your_database_name

首先进入backend,backend_algo,frontend,安装python依赖项以及nodejs和vue的依赖项，依照readme.md即可

然后运行代码，一共需要开启4个powershell终端，分别运行 

业务层后端

```bash
conda activate fastapi
cd backend
uvicorn main:app --port  8080
```

算法层后端

```bash
conda activate fastapi
cd backend_algo
uvicorn main:app --port 8001
```

chroma向量数据库

```bash
conda activate fastapi
cd backend_algo
chroma run --path ./data_vector_db --port 8002
```

其中data_vector_db名字可以修改，其余端口不得修改

前端网页

```bash
conda activate fastapi
cd frontend
npm install
npm run dev
```

运行前端网页时会在日志中提示网页地址，ctrl+左击鼠标可打开网页，进行注册，登录后即可使用，使用流程为：选定数据集，作为搜索/上传论文的范围，从本地上传论文，输入文档标题，章节标题，可构造多级章节，输入提示词，点击反馈，等待ai回复，可原地交互式编辑并再次反馈，最后点击新对话，即可将对话历史和论文存入关系数据库，此时点击导出可以导出为word到本地。

选定数据集是为用户指定文献范围用的，可以将不同学科的论文上传到不同的数据集中，数据集在暴露在localhost:8002的chroma向量数据库中。每次选定数据集后，在用户发送提示词给ai时，会先在后端使用chroma向量数据库的query方法retrieval搜索最相关数据，打包发送给ai，以便ai在参考文献基础上进行作答。



### 三. 开发文档

如果想要了解项目结构，下面作简单说明

关系数据库中有三个表，用户表，论文表和历史记录表，其中论文表和历史记录表均有用户id这一外键来对应其创作者。后续将引入templates模板表。

后端提供了业务函数接口，分别在backend/routers下以及backend/main.py中，后端算法提供了算法函数接口，目前只有chat和chat/stream作为ai聊天接口，但没有直接与前端通信，而是由业务层后端feedback/stream接口转发。backend/utils放了一些辅助函数，使得代码设计符合封装性原则

后端的主要接口分别有：

​	1.user相关，用于登录注册，认证，查看个人信息等

​	2.上传论文接口，它实现了将用户上传的pdf提取纯文本，发给chroma，作词向量嵌入的功能

​	3.生成历史记录、论文

​	4.与模型聊天feedback/stream

​	5.选择文献范围

前端的组件结构：

​	pages定义了若干页面，components中的asidenavbar为侧边导航栏的内容，其中主要有：profile为个人主页的用户信息，Aihelper为论文写作助手页面。

​	由于要实现多级标题，我采用多叉树的左子女右兄弟二叉树结构来实现，sectionitem定义了该论文树的单个节点，作为子组件导入父组件aihelper中，aihelper则管理整棵论文树的状态。

​	为实现打字特效，定义了一系列函数，包括oncontentinput,oncompositionstart,oncompositionend,oncontentfocus,savecaret,restorecaret,typewrittereffect等，为实现模型输出的打字特效定义了typewrittereffect，但是会出现用户输入时光标跳转到开头的问题，因此我区分了用户输入状态和ai反馈状态，对光标位置进行管理。

​	为实现多轮对话，我将messages设置为一个数组，每次用户的输入和模型的回答会被加入其中，在下一次用户反馈时一并发送给后端feedback/stream,在后端定义了truncate函数，设置了上下文滑动窗口来限制最大长度。



### 测试

​	基础功能均实现，在我的essays论文中我上传了一篇《复旦大学保研白皮书》，然后让它就保研注意事项和保研关键时间节点为两个子章节进行写作，输出内容没有跑题并且正确引用文献内容。删除子章节的递归删除也正确实现，并且不允许删除根章节。导出功能良好，上传历史和论文也都能正常工作，并且我已用mysql CommandLineClient进行检查，将历史和论文正确存入关系数据库中。

    上面是pj0.5的内容，现作补充：在algo_opt目录下，有prompts.json为提示词，分别输入基准模型和实验提供的千问模型，由于我使用的是kimi的api进行问答数据构建，因此基准数据命名为kimi_outputs和kimi_output_ref，前者是模型生成的论文，后者是参考文献列表。



### 调试

​	目前有一些小问题未修复：1.刷新后用户需要重新认证。2.上传论文较慢