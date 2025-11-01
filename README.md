# 数字创新实验室 - Vue 3 单页应用

一个现代化的科技风格单页应用，展示数字创新实验室的服务和项目。

## 🚀 技术栈

- **Vue 3** - 使用 Composition API
- **TypeScript** - 类型安全
- **Vite** - 快速构建工具
- **Vue Router** - 路由管理
- **CSS3** - 动画和响应式设计

## 📦 安装和运行

### 环境要求

- Node.js >= 18.0.0
- npm >= 8.0.0

### 安装依赖

```bash
npm install
```

### 开发模式

```bash
npm run dev
```

应用将在 `http://localhost:3000` 启动

### 构建生产版本

```bash
npm run build
```

### 预览生产版本

```bash
npm run preview
```

## 🎨 功能特性

### 🎯 核心功能

- **响应式设计** - 完美适配桌面、平板和移动设备
- **平滑动画** - 页面滚动动画、悬停效果、打字机效果
- **现代UI** - 深色主题配合科技蓝/紫渐变色彩
- **交互式组件** - 项目模态框、联系表单、数字统计动画

### 📱 页面结构

1. **导航栏 (Header)**
   - 固定顶部，滚动时背景模糊效果
   - 平滑滚动锚点定位
   - 响应式移动端菜单

2. **首页横幅 (Hero Section)**
   - 全屏渐变背景
   - 动态粒子效果
   - 打字机效果标题
   - 几何图形动画

3. **服务展示 (Services)**
   - 4个服务卡片
   - 悬停抬升效果
   - 边框光晕动画

4. **项目展示 (Projects)**
   - 网格布局展示6个项目
   - 悬停遮罩效果
   - 点击展开模态框

5. **关于我们 (About)**
   - 图文结合布局
   - 数字统计动画
   - 滚动触发效果

6. **联系表单 (Contact)**
   - 表单验证
   - 提交成功提示
   - 响应式布局

7. **页脚 (Footer)**
   - 社交媒体图标
   - 快速链接
   - 版权信息

## 🎭 设计特色

### 配色方案
- **主色调**: 科技蓝 (#00d4ff)
- **次要色**: 紫色 (#7c3aed)
- **强调色**: 橙色 (#f59e0b)
- **背景**: 深色渐变

### 字体
- **主字体**: Inter (Google Fonts)
- **字重**: 300-700
- **响应式字体大小**: 使用 clamp() 函数

### 动画效果
- **滚动动画**: Intersection Observer API
- **粒子效果**: CSS 动画
- **悬停效果**: CSS transitions
- **打字机效果**: JavaScript 实现
- **数字动画**: 计数器效果

## 🔧 开发工具

### 代码检查和格式化

```bash
# ESLint 检查
npm run lint

# Prettier 格式化
npm run format
```

### 项目结构

```
src/
├── assets/
│   ├── css/
│   │   └── main.css          # 全局样式
│   └── images/               # 图片资源
├── components/
│   ├── AppHeader.vue         # 头部组件
│   ├── AppFooter.vue         # 底部组件
│   ├── AIIcon.vue           # AI 图标
│   ├── CloudIcon.vue        # 云图标
│   ├── DataIcon.vue         # 数据图标
│   └── BlockchainIcon.vue   # 区块链图标
├── views/
│   └── Home.vue             # 首页视图
├── App.vue                  # 根组件
└── main.ts                  # 入口文件
```

## 🌟 性能优化

- **代码分割**: 路由级别的懒加载
- **图片优化**: 使用 CDN 图片服务
- **CSS 优化**: 使用 CSS 变量和现代特性
- **动画优化**: 使用 transform 和 opacity 属性

## 📱 响应式断点

- **移动端**: < 768px
- **平板**: 768px - 1024px
- **桌面**: > 1024px

## 🤝 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🌐 浏览器支持

- Chrome (最新版本)
- Firefox (最新版本)
- Safari (最新版本)
- Edge (最新版本)

---

**数字创新实验室** © 2024