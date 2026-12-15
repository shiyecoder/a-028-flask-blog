# 基于Flask的博客网站设计与实现

**项目编号** `A-028`  
**技术栈** Flask

需要源码、SQL 或配套资料，请通过[领取说明](https://github.com/shiyecoder/project-showcase/blob/main/GET-PROJECT.md)里的微信或抖音联系，发送「领取项目 A-028，基于Flask的博客网站设计与实现」。具体材料以回复为准。

## 项目简介

本项目根据《开题报告.docx》的设计目标，搭建一个功能完善的个性化博客平台。后端使用 Python（Flask 框架，JWT 认证），数据库使用 MySQL 8.0，前端使用 HTML5 + CSS3 + 原生 JavaScript + ECharts 图表库。系统分为「前台门户」与「后台管理」两大端，采用 RBAC（基于角色的菜单权限）模型。

**主题配色**　深蓝（#1e3a5f）+ 商务灰（#475569）+ 青色点缀（#0ea5e9），禁用紫色和橙色。

**整体风格**　商业化、专业、扁平、克制。

#### 适用角色

- 菜单管理（hidden=1，不在分配菜单树中显示）。
- **列表字段**　角色名、编码、描述、创建时间、操作。
- 内置角色（admin / editor / user，id=1/2/3）不可删除。
- 保存时采用「覆盖式」更新，但保留该角色原本拥有的隐藏菜单，避免误删超管的「菜单管理」权限。

#### 核心功能

时间格式化全局函数（utils.format_time），统一 YYYY-MM-DD HH:mm:ss。

**认证与个人中心**

- 用户注册（用户名/密码/昵称/邮箱），密码 bcrypt 加密。
- **个人信息**　查看与修改昵称、邮箱、简介。
- **上传/更换头像**　上传完成后右上角头像同步更新。

**后台 - 仪表盘（首页）**

文章发布趋势（近 30 天折线图）。当日访问/浏览统计（仪表图或柱图）。

**后台 - 内容管理**

- **评论管理**　列表（文章/用户/内容/时间），删除，回复（管理员回复）。
- **公告管理**　增删改查、封面图片。
- **轮播图管理**　图片上传、链接、排序、启用/禁用。

- **用户列表**　搜索（用户名/角色/状态），分页，启用/禁用，重置密码，分配角色。

**后台 - 系统管理**

- 菜单管理（仅超管可见，且在分配菜单弹窗中隐藏"菜单管理"节点）：树形列表，新增/编辑/删除菜单，字段（父节点/名称/图标/路径/排序/类型/隐藏）。
- **角色管理**　增删改查，为角色分配菜单（树形勾选）。
- **操作日志**　记录登录/关键操作。

接收用户前台反馈，回复处理。

**前台门户**

- **首页**　轮播图 + 推荐文章 + 最新文章 + 热门标签 + 公告。
- **文章列表**　按分类/标签/关键词搜索 + 分页。
- **文章详情**　内容展示、浏览数自增、点赞、收藏、评论与回复（楼中楼）。
- **个人中心**　我的资料、我的文章（增删改）、我的收藏、我的评论、修改密码、上传头像、意见反馈。
- 登录、注册（独立美化页面，配主题背景图）。

- **所有页面共用同一套版式**　顶部为 navbar 导航条（品牌名 + 菜单 + 当前用户），主体为内容区，管理端页面在左侧多一列功能菜单，窄屏时自动收起。

每次访问详情接口同时把 view_count 自增 1，作为运营统计的基础数据。为避免 SELECT 后再次查询，函数内手动把 +1 反映到返回值。

删除时同样通过 GREATEST(comment_count-1, 0) 维护文章上的冗余计数，并校验「编辑/超管或本人」才能删除。

此外，所有业务接口都遵循「校验失败立即 return fail(...)」的写法，前端 apiPost 收到非 0 code 时统一通过 toast 弹窗提示。

#### 系统设计

- **原生 JavaScript**　fetch 封装为 apiGet/apiPost，免引入框架，加载快。

为简化代码，未使用 ORM。所有 SQL 直接以参数化方式编写，避免 SQL 注入。

## 界面截图

[![演示视频 00:02](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/01.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/01.jpg)
[![用户注册页面](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/02.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/02.jpg)

[![用户登录页面](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/03.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/03.jpg)
[![前台文章列表页面](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/04.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/04.jpg)

[![文章详情页面](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/05.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/05.jpg)
[![系统首页（1）](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/06.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/06.jpg)

[![系统首页（2）](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/07.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/07.jpg)
[![后台仪表盘页面](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/08.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/08.jpg)

[![后台用户管理页面](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/09.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/09.jpg)
[![后台文章管理页面](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/10.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-028/10.jpg)

图片来自演示视频截帧、项目文档中的界面图。

### 演示视频

原项目包含演示视频。联系时发送「领取项目 A-028」，可一并询问对应视频。

[返回项目总目录](https://github.com/shiyecoder/project-showcase)
