# Memory — 经验与知识积累

<!-- 长期记忆：跨会话的经验、偏好、项目知识 -->
<!-- 每次新对话开启时自动加载到系统上下文 -->
<!-- 可在此记录：用户偏好、项目约定、踩过的坑、常用模式等 -->

## 项目知识
- 本项目使用 DDD（领域驱动设计）分层架构：domain / application / infrastructure / adapters
- 系统提示词通过 `RichSystemPromptBuilder` 构建，记忆通过 `extra` 字典传递
- 日志使用 `qai.platform.logging.get_logger`

## 用户偏好
<!-- 在此记录用户的编码风格偏好、常用工具等 -->

## 经验教训
<!-- 在此记录跨会话积累的经验 -->
