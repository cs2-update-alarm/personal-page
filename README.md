# 项文浩个人作品集

静态响应式个人网站，包含：

- 个人首页、能力与经历介绍
- 品牌系统、增长内容与视觉作品筛选
- 数据驱动的项目详情页
- 原始品牌手册 PDF 查看入口
- 11 个可点击项目，包含新增综合作品集与美妆个护作品集

## 本地预览

在项目目录启动任意静态文件服务器，例如：

```powershell
python -m http.server 4173
```

然后访问 `http://localhost:4173`。

## 在线发布

仓库已配置 GitHub Pages 自动部署。每次向 `main` 分支推送更新后，
`.github/workflows/pages.yml` 会重新生成并发布网站，公开链接保持不变。

发布前可在本地验证精简站点：

```powershell
node tools/build-site.mjs
```

首次发布可双击 `publish-github.cmd`。完成一次 GitHub 设备授权后，脚本会：

- 创建公开的 `personal-page` 仓库
- 推送网站与自动部署工作流
- 启用 GitHub Pages
- 等待部署完成并显示固定分享链接
