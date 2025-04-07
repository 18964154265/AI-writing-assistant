CREATE DATABASE IF NOT EXISTS ai_writing_assistant;
USE ai_writing_assistant;

-- 用户表

-- 论文表
CREATE TABLE essays (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,  -- 原始论文文本
    vector JSON NOT NULL,   -- 论文的向量化表示，存储 JSON 格式
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 搜索历史表
CREATE TABLE search_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    query VARCHAR(500) NOT NULL,  -- 用户搜索的关键词
    result_essay_id INT,          -- 匹配到的论文 ID
    searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (result_essay_id) REFERENCES essays(id) ON DELETE SET NULL
);

-- AI 提示词记录表
CREATE TABLE ai_prompts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    prompt TEXT NOT NULL,  -- 用户输入的提示词
    generated_text TEXT,   -- AI 生成的文本（可选）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
