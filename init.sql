-- ============================================================
-- 基于 Python 的博客网站系统 - 数据库初始化脚本
-- 数据库：MySQL 8.0   字符集：utf8mb4
-- ============================================================

DROP DATABASE IF EXISTS `python_blog`;
CREATE DATABASE `python_blog` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `python_blog`;

-- ----------------------------
-- 角色表
-- ----------------------------
CREATE TABLE `role` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(50) NOT NULL COMMENT '角色名称',
  `code` VARCHAR(50) NOT NULL UNIQUE COMMENT '角色编码',
  `description` VARCHAR(200) DEFAULT '' COMMENT '描述',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) COMMENT='角色表';

INSERT INTO `role` (`name`,`code`,`description`,`created_at`) VALUES
('超级管理员','admin','拥有所有权限','2025-09-15 10:20:00'),
('内容编辑','editor','负责内容运营','2025-09-22 09:30:00'),
('普通用户','user','前台注册用户','2025-09-25 14:05:00');

-- ----------------------------
-- 菜单表
-- ----------------------------
CREATE TABLE `menu` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `parent_id` INT NOT NULL DEFAULT 0 COMMENT '父级ID',
  `name` VARCHAR(50) NOT NULL COMMENT '菜单名称',
  `path` VARCHAR(120) DEFAULT '' COMMENT '前端路由',
  `icon` VARCHAR(50) DEFAULT '' COMMENT '图标',
  `sort` INT NOT NULL DEFAULT 0 COMMENT '排序',
  `type` TINYINT NOT NULL DEFAULT 1 COMMENT '1目录 2菜单',
  `hidden` TINYINT NOT NULL DEFAULT 0 COMMENT '是否在分配菜单中隐藏',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) COMMENT='菜单表';

INSERT INTO `menu` (`id`,`parent_id`,`name`,`path`,`icon`,`sort`,`type`,`hidden`,`created_at`) VALUES
(1,0,'仪表盘','/dashboard','dashboard',1,2,0,'2025-09-16 09:00:00'),
(2,0,'内容管理','','article',2,1,0,'2025-09-16 09:01:00'),
(3,2,'文章管理','/article','file',1,2,0,'2025-09-16 09:02:00'),
(4,2,'分类管理','/category','folder',2,2,0,'2025-09-16 09:03:00'),
(5,2,'标签管理','/tag','tag',3,2,0,'2025-09-16 09:04:00'),
(6,2,'评论管理','/comment','message',4,2,0,'2025-09-16 09:05:00'),
(7,2,'公告管理','/notice','notice',5,2,0,'2025-09-16 09:06:00'),
(8,2,'轮播管理','/banner','image',6,2,0,'2025-09-16 09:07:00'),
(9,0,'用户管理','/user','user',3,2,0,'2025-09-16 09:08:00'),
(10,0,'系统管理','','setting',4,1,0,'2025-09-16 09:09:00'),
(11,10,'菜单管理','/menu','menu',1,2,1,'2025-09-16 09:10:00'),
(12,10,'角色管理','/role','team',2,2,0,'2025-09-16 09:11:00'),
(13,10,'操作日志','/log','log',3,2,0,'2025-09-16 09:12:00'),
(14,0,'反馈管理','/feedback','feedback',5,2,0,'2025-09-16 09:13:00'),
(15,0,'个人中心','/profile','profile',99,2,0,'2025-09-16 09:14:00');

-- ----------------------------
-- 角色-菜单
-- ----------------------------
CREATE TABLE `role_menu` (
  `role_id` INT NOT NULL,
  `menu_id` INT NOT NULL,
  PRIMARY KEY (`role_id`,`menu_id`)
) COMMENT='角色-菜单关联表';

-- 超管：全部
INSERT INTO `role_menu` (`role_id`,`menu_id`)
SELECT 1, id FROM `menu`;
-- 编辑：内容相关 + 仪表盘 + 个人中心 + 反馈
INSERT INTO `role_menu` (`role_id`,`menu_id`) VALUES
(2,1),(2,2),(2,3),(2,4),(2,5),(2,6),(2,7),(2,8),(2,14),(2,15);
-- 普通用户：个人中心
INSERT INTO `role_menu` (`role_id`,`menu_id`) VALUES (3,15);

-- ----------------------------
-- 用户表
-- ----------------------------
CREATE TABLE `user` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `username` VARCHAR(50) NOT NULL UNIQUE COMMENT '账号',
  `password` VARCHAR(200) NOT NULL COMMENT 'bcrypt 密码',
  `nickname` VARCHAR(50) DEFAULT '' COMMENT '昵称',
  `email` VARCHAR(100) DEFAULT '',
  `avatar` VARCHAR(255) DEFAULT '/uploads/default_avatar.png',
  `intro` VARCHAR(255) DEFAULT '' COMMENT '简介',
  `role_id` INT NOT NULL DEFAULT 3,
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '1正常 0禁用',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `idx_role` (`role_id`)
) COMMENT='用户表';

-- 密码统一为 123456 的 bcrypt 哈希
-- $2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK
INSERT INTO `user` (`username`,`password`,`nickname`,`email`,`avatar`,`intro`,`role_id`,`status`,`created_at`) VALUES
('admin','$2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK','超级管理员','admin@blog.com','/uploads/avatars/b01.jpg','系统管理员',1,1,'2025-09-20 10:00:00'),
('editor','$2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK','内容小编','editor@blog.com','/uploads/avatars/b02.jpg','内容运营',2,1,'2025-09-28 11:00:00'),
('zhangsan','$2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK','苏小满','zs@qq.com','/uploads/avatars/b03.jpg','热爱技术',3,1,'2025-10-02 15:30:00'),
('lisi','$2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK','林清越','ls@qq.com','/uploads/avatars/b04.jpg','前端开发者',3,1,'2025-10-08 09:12:00'),
('wangwu','$2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK','陈知夏','ww@163.com','/uploads/avatars/b05.jpg','后端工程师',3,1,'2025-10-15 18:45:00'),
('zhaoliu','$2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK','周雨桐','zl@163.com','/uploads/avatars/b06.jpg','学生党',3,1,'2025-10-22 21:10:00'),
('sunqi','$2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK','孙悦然','sq@126.com','/uploads/avatars/b07.jpg','摄影爱好者',3,1,'2025-11-01 08:22:00'),
('zhouba','$2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK','沈亦舟','zb@126.com','/uploads/avatars/b08.jpg','旅游博主',3,1,'2025-11-12 16:00:00'),
('wujiu','$2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK','许南乔','wj@gmail.com','/uploads/avatars/b09.jpg','美食家',3,1,'2025-11-25 12:30:00'),
('zhengshi','$2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK','郑一诺','zs10@gmail.com','/uploads/avatars/b10.jpg','健身达人',3,0,'2025-12-05 19:50:00'),
('liuyi','$2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK','刘一禾','ly11@qq.com','/uploads/avatars/b11.jpg','读书人',3,1,'2025-12-18 09:00:00'),
('chener','$2b$12$apPXJkyPbW38wkTB8MBZIepBS69JJe2/F0je3wmGRgLzVJbkrjmMK','陈尔','ce12@qq.com','/uploads/avatars/b12.jpg','开源爱好者',3,1,'2026-01-04 14:00:00');

-- ----------------------------
-- 分类
-- ----------------------------
CREATE TABLE `category` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(50) NOT NULL UNIQUE,
  `description` VARCHAR(200) DEFAULT '',
  `sort` INT NOT NULL DEFAULT 0,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) COMMENT='文章分类';

INSERT INTO `category` (`name`,`description`,`sort`,`created_at`) VALUES
('技术分享','编程、框架、工具相关',1,'2025-09-25 10:00:00'),
('生活随笔','日常生活与思考',2,'2025-09-28 11:30:00'),
('旅行游记','旅行见闻',3,'2025-10-05 09:20:00'),
('读书笔记','读书心得',4,'2025-10-12 15:00:00'),
('美食推荐','美食制作与推荐',5,'2025-10-20 18:40:00'),
('影视评论','电影、剧集评论',6,'2025-11-02 21:10:00');

-- ----------------------------
-- 标签
-- ----------------------------
CREATE TABLE `tag` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(50) NOT NULL UNIQUE,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) COMMENT='标签';

INSERT INTO `tag` (`name`,`created_at`) VALUES
('Python','2025-09-26 10:00:00'),
('Flask','2025-09-27 11:00:00'),
('Django','2025-09-28 14:00:00'),
('MySQL','2025-09-30 09:30:00'),
('JavaScript','2025-10-03 16:20:00'),
('HTML','2025-10-08 19:10:00'),
('CSS','2025-10-12 21:00:00'),
('成长','2025-10-18 08:00:00'),
('美食','2025-10-25 12:30:00'),
('摄影','2025-11-04 17:30:00'),
('生活','2025-11-12 20:00:00'),
('旅行','2025-11-22 09:30:00');

-- ----------------------------
-- 文章
-- ----------------------------
CREATE TABLE `article` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `title` VARCHAR(200) NOT NULL,
  `cover` VARCHAR(255) DEFAULT '/uploads/default_cover.png',
  `summary` VARCHAR(500) DEFAULT '',
  `content` LONGTEXT,
  `category_id` INT NOT NULL,
  `author_id` INT NOT NULL,
  `view_count` INT NOT NULL DEFAULT 0,
  `like_count` INT NOT NULL DEFAULT 0,
  `comment_count` INT NOT NULL DEFAULT 0,
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '1已发布 0草稿',
  `is_recommend` TINYINT NOT NULL DEFAULT 0,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `idx_cate` (`category_id`),
  KEY `idx_author` (`author_id`),
  KEY `idx_status` (`status`)
) COMMENT='文章';

INSERT INTO `article` (`title`,`cover`,`summary`,`content`,`category_id`,`author_id`,`view_count`,`like_count`,`comment_count`,`status`,`is_recommend`,`created_at`,`updated_at`) VALUES
('Python 入门第一步：环境搭建','/uploads/tech-1.jpg','从零开始安装 Python 环境','本文介绍如何在 Windows 系统下完成 Python 3.11 的安装与环境配置，包含 pip 镜像源设置等内容...',1,2,328,42,3,1,1,'2025-10-01 09:30:00','2025-10-01 09:30:00'),
('Flask 框架快速上手指南','/uploads/tech-2.jpg','Flask 是 Python 最受欢迎的轻量级 Web 框架','Flask 因其简洁、灵活而广受欢迎。本文带你完成第一个 Flask 应用...',1,2,512,68,4,1,1,'2025-10-08 14:15:00','2025-10-09 10:00:00'),
('MySQL 索引设计实战','/uploads/tech-3.jpg','合理的索引能让查询性能提升数十倍','本文从 B+ 树原理出发，结合实际表结构讲解索引设计原则...',1,2,275,33,2,1,0,'2025-10-15 19:40:00','2025-10-15 19:40:00'),
('我的第一次川藏行','/uploads/travel-1.jpg','318 国道，永远值得','从成都出发，沿着 318 一路向西，14 天的旅程让我重新认识了自己...',3,3,896,124,5,1,1,'2025-10-22 21:00:00','2025-10-22 21:00:00'),
('深夜食堂：一碗番茄面的治愈','/uploads/food-1.jpg','简单的食物最能温暖人心','下班回家，煮一碗最简单的番茄鸡蛋面，是我对自己最好的犒赏...',5,4,453,77,3,1,0,'2025-11-02 22:10:00','2025-11-02 22:10:00'),
('《活着》读后感','/uploads/book-1.jpg','人是为活着本身而活着','余华的《活着》读完良久久久不能平静，福贵的一生让人深思...',4,5,621,98,4,1,1,'2025-11-10 16:45:00','2025-11-10 16:45:00'),
('JavaScript 闭包到底是什么','/uploads/tech-4.jpg','一文读透 JS 闭包','闭包是 JavaScript 中最常见也最容易让人困惑的概念之一...',1,2,389,55,2,1,0,'2025-11-18 10:00:00','2025-11-18 10:00:00'),
('CSS Grid 与 Flex 的选择','/uploads/tech-5.jpg','现代布局两大利器','在做现代页面布局时，到底应该用 Grid 还是 Flex？本文给你答案...',1,4,267,28,1,1,0,'2025-11-25 09:20:00','2025-11-25 09:20:00'),
('云南大理三日游攻略','/uploads/travel-2.jpg','苍山洱海，风花雪月','大理是值得反复来的地方。本攻略涵盖三日精华路线...',3,7,734,86,3,1,1,'2025-12-03 18:30:00','2025-12-03 18:30:00'),
('用 Python 自动整理桌面','/uploads/tech-1.jpg','30 行代码解放双手','分享一个用 Python 自动按文件类型整理桌面的小脚本...',1,2,478,61,4,1,0,'2025-12-12 11:50:00','2025-12-12 11:50:00'),
('关于成长，我想说的','/uploads/life-1.jpg','慢慢来，比较快','工作三年，回头看那些焦虑的瞬间，其实都是成长...',2,8,356,49,2,1,0,'2025-12-20 20:00:00','2025-12-20 20:00:00'),
('一份不踩雷的西安美食清单','/uploads/food-2.jpg','本地人推荐','回民街不是西安美食的全部。本文推荐 12 家本地人才知道的小馆子...',5,9,592,73,3,1,1,'2025-12-28 19:15:00','2025-12-28 19:15:00'),
('Django 与 Flask 怎么选','/uploads/tech-2.jpg','两大框架对比','大型项目选 Django，小项目选 Flask？事情没那么简单...',1,2,431,52,2,1,0,'2026-01-05 14:00:00','2026-01-05 14:00:00'),
('我的 2025 年度总结','/uploads/life-2.jpg','回顾与展望','2025 年于我而言是充满变化的一年，记录下来作为回望...',2,11,289,38,1,1,0,'2026-01-12 22:30:00','2026-01-12 22:30:00'),
('街头摄影入门：设备与构图','/uploads/life-3.jpg','一台相机和一颗发现的眼睛','街头摄影不在器材，而在观察。本文分享我的入门心得...',2,7,367,46,2,1,0,'2026-01-20 16:00:00','2026-01-20 16:00:00'),
('草稿：待发布的文章','/uploads/life-1.jpg','这是一个草稿','草稿内容...',2,3,0,0,0,0,0,'2026-02-01 10:00:00','2026-02-01 10:00:00'),
('我的开源之路：从 issue 到 PR','/uploads/tech-3.jpg','普通开发者也能参与开源社区','开源不是大佬的专利，从修改文档、修复一个小 bug 开始，每个人都可以成为贡献者。本文记录我提交第一个 PR 的全过程...',1,3,128,15,2,1,0,'2025-11-08 21:00:00','2025-11-08 21:00:00'),
('给新手的 Vue3 上手指南','/uploads/tech-4.jpg','组合式 API 入门','Vue3 的组合式 API 让逻辑组织更清晰，本文从零开始带你写一个 Todo 应用...',1,3,212,28,1,1,0,'2025-12-15 14:00:00','2025-12-15 14:00:00'),
('我的极简主义生活实践','/uploads/life-2.jpg','断舍离一年的真实感受','开始践行极简主义已经一年，从衣柜到桌面，从社交到工作，本文分享真实的得与失...',2,5,167,21,1,1,0,'2025-11-28 19:30:00','2025-11-28 19:30:00'),
('一个后端的前端学习路线','/uploads/tech-5.jpg','三个月从陌生到能写页面','作为一名后端工程师，今年决定补齐前端短板。整理这份从 HTML/CSS/JS 到 Vue 的实战路线...',1,5,189,24,1,1,0,'2025-12-22 10:00:00','2025-12-22 10:00:00'),
('云南摄影攻略：丽江与香格里拉','/uploads/travel-3.jpg','光影中的高原秘境','两次进藏未成，转战滇西。本文是 7 天滇西摄影行记录，含机位、时间与作品分享...',3,6,254,31,2,1,1,'2025-12-05 15:00:00','2025-12-05 15:00:00'),
('我读《人类简史》','/uploads/book-2.jpg','认知革命到科学革命','尤瓦尔·赫拉利的《人类简史》打开了一种宏大的视角，本文是我的读后笔记与思考...',4,6,143,18,1,1,0,'2026-01-08 22:00:00','2026-01-08 22:00:00'),
('一周不点外卖的厨房记录','/uploads/food-3.jpg','下厨真的能省钱也能减压','坚持一周自己做饭，记录每一餐的菜单与心情...',5,9,176,22,1,1,0,'2025-12-18 19:00:00','2025-12-18 19:00:00'),
('豆瓣 9.3 的《肖申克的救赎》新感','/uploads/movie-1.jpg','十年后再看依然震撼','十年前看过一次只觉得故事好，十年后再看才懂希望与自由的重量...',6,10,198,26,1,1,0,'2026-01-15 21:00:00','2026-01-15 21:00:00');

-- ----------------------------
-- 文章-标签
-- ----------------------------
CREATE TABLE `article_tag` (
  `article_id` INT NOT NULL,
  `tag_id` INT NOT NULL,
  PRIMARY KEY(`article_id`,`tag_id`)
) COMMENT='文章-标签';

INSERT INTO `article_tag` (`article_id`,`tag_id`) VALUES
(1,1),(2,1),(2,2),(3,4),(3,1),(4,12),(4,11),(5,9),(5,11),
(6,8),(6,11),(7,5),(8,6),(8,7),(9,12),(9,10),(10,1),(10,8),
(11,8),(11,11),(12,9),(13,1),(13,2),(13,3),(14,11),(14,8),
(15,10),(15,11),
(17,1),(17,8),(18,5),(18,7),(19,11),(19,8),(20,1),(20,5),
(21,10),(21,12),(22,11),(23,9),(23,11),(24,11);

-- ----------------------------
-- 评论
-- ----------------------------
CREATE TABLE `comment` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `article_id` INT NOT NULL,
  `user_id` INT NOT NULL,
  `parent_id` INT NOT NULL DEFAULT 0,
  `content` VARCHAR(1000) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `idx_art` (`article_id`)
) COMMENT='评论';

INSERT INTO `comment` (`article_id`,`user_id`,`parent_id`,`content`,`created_at`) VALUES
(1,3,0,'写得很清楚，对新手很友好','2025-10-02 09:00:00'),
(1,4,0,'pip 镜像那段帮了大忙','2025-10-03 11:30:00'),
(1,2,1,'谢谢支持~','2025-10-03 14:00:00'),
(2,5,0,'Flask 真的很好上手','2025-10-09 16:20:00'),
(2,6,0,'期待 Flask 进阶教程','2025-10-10 19:50:00'),
(2,2,5,'后续会更新，敬请关注','2025-10-11 10:00:00'),
(2,7,0,'已收藏','2025-10-12 21:30:00'),
(3,8,0,'索引这块讲得透彻','2025-10-16 09:15:00'),
(3,9,0,'B+ 树那段再深入点就好了','2025-10-17 14:00:00'),
(4,10,0,'川藏线我的梦想','2025-10-23 20:00:00'),
(4,11,0,'风景太美了','2025-10-24 08:30:00'),
(4,12,0,'求详细攻略','2025-10-25 19:40:00'),
(4,3,12,'下篇就出攻略','2025-10-26 09:00:00'),
(4,4,0,'已收藏，准备国庆出发','2025-10-27 11:00:00'),
(5,3,0,'看饿了！','2025-11-03 22:00:00'),
(5,5,0,'同款治愈','2025-11-04 18:00:00'),
(5,7,0,'明天就煮','2025-11-05 09:30:00'),
(6,8,0,'《活着》是我心头的一本书','2025-11-11 21:00:00'),
(6,9,0,'读完哭了','2025-11-12 12:00:00'),
(6,10,0,'余华文字真好','2025-11-13 14:00:00'),
(6,11,0,'推荐给朋友了','2025-11-14 16:00:00'),
(7,3,0,'闭包终于懂了','2025-11-19 10:30:00'),
(7,5,0,'举例特别好','2025-11-20 11:00:00'),
(7,4,0,'闭包的例子讲得通透','2025-11-21 09:00:00'),
(8,4,0,'实用','2025-11-26 09:00:00'),
(8,5,0,'Grid 我已经离不开了','2025-11-27 11:00:00'),
(8,6,0,'Flex 主轴交叉轴还是要分清','2025-11-28 14:00:00'),
(9,11,0,'下个月就去！','2025-12-04 19:00:00'),
(9,12,0,'感谢攻略','2025-12-05 21:00:00'),
(9,3,0,'大理我也很喜欢','2025-12-06 10:00:00'),
(10,4,0,'脚本太好用了','2025-12-13 14:00:00'),
(10,5,0,'已经在用','2025-12-14 16:30:00'),
(10,6,0,'Python 真香','2025-12-15 18:00:00'),
(10,7,0,'感谢分享','2025-12-16 20:30:00'),
(11,3,0,'共鸣','2025-12-21 11:00:00'),
(11,4,0,'加油','2025-12-22 14:00:00'),
(12,5,0,'下次去试试','2025-12-29 19:00:00'),
(12,7,0,'西安欢迎你','2025-12-30 12:00:00'),
(12,8,0,'肉夹馍是真的香','2025-12-31 13:00:00'),
(13,9,0,'我选 Flask','2026-01-06 10:00:00'),
(13,11,0,'Django 真香警告','2026-01-07 15:00:00'),
(13,5,0,'Django 自带 admin 真的香','2026-01-08 17:00:00'),
(14,3,0,'年度总结写得真诚','2026-01-13 21:00:00'),
(14,6,0,'年度总结是好习惯','2026-01-14 10:00:00'),
(15,4,0,'摄影爱好者支持一个','2026-01-21 10:00:00'),
(15,8,0,'构图建议很实用','2026-01-22 14:00:00'),
(15,7,0,'相机和发现的眼睛，深以为然','2026-01-22 18:00:00'),
(17,4,0,'自己也想试试提 PR','2025-11-09 09:30:00'),
(17,5,0,'文档贡献是最容易上手的','2025-11-10 14:00:00'),
(18,6,0,'Vue3 组合式 API 真的清爽','2025-12-16 19:00:00'),
(19,3,0,'断舍离一开始最难','2025-11-29 09:00:00'),
(20,4,0,'路线收藏了','2025-12-23 11:00:00'),
(21,3,0,'丽江古城太美了','2025-12-06 10:00:00'),
(21,8,0,'香格里拉夜空真的震撼','2025-12-07 22:00:00'),
(22,5,0,'认知革命那段印象最深','2026-01-09 21:00:00'),
(23,11,0,'自己做饭真的更健康','2025-12-19 12:00:00'),
(24,12,0,'肖申克 yyds','2026-01-16 22:30:00');

-- ----------------------------
-- 收藏
-- ----------------------------
CREATE TABLE `favorite` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NOT NULL,
  `article_id` INT NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY `uk_uf` (`user_id`,`article_id`)
) COMMENT='收藏';

INSERT INTO `favorite` (`user_id`,`article_id`,`created_at`) VALUES
(3,2,'2025-10-10 12:00:00'),(3,4,'2025-10-23 22:00:00'),
(3,1,'2025-10-05 10:00:00'),(3,7,'2025-11-20 14:00:00'),(3,13,'2026-01-06 11:30:00'),
(4,4,'2025-10-25 12:00:00'),(4,9,'2025-12-04 20:30:00'),
(4,2,'2025-10-12 16:00:00'),(4,11,'2025-12-22 13:00:00'),
(5,2,'2025-10-09 17:00:00'),(5,6,'2025-11-12 09:00:00'),
(5,4,'2025-10-26 09:00:00'),(5,9,'2025-12-04 19:00:00'),(5,15,'2026-01-21 11:00:00'),
(6,7,'2025-11-19 11:30:00'),(6,10,'2025-12-13 17:00:00'),
(6,1,'2025-10-04 12:00:00'),(6,5,'2025-11-04 09:00:00'),
(7,12,'2025-12-29 20:00:00'),
(7,3,'2025-10-17 16:00:00'),(7,8,'2025-11-26 10:00:00'),(7,14,'2026-01-13 22:00:00'),
(8,4,'2025-10-26 10:00:00'),
(8,2,'2025-10-10 18:30:00'),(8,12,'2025-12-29 22:00:00'),
(9,3,'2025-10-18 14:00:00'),
(9,5,'2025-11-04 14:00:00'),(9,11,'2025-12-21 13:00:00'),
(10,6,'2025-11-12 14:30:00'),(10,15,'2026-01-22 09:00:00'),
(11,15,'2026-01-21 12:00:00'),
(11,1,'2025-10-03 19:00:00'),(11,9,'2025-12-04 22:00:00'),
(12,4,'2025-10-25 14:00:00'),(12,13,'2026-01-07 16:00:00');

-- ----------------------------
-- 点赞日志
-- ----------------------------
CREATE TABLE `like_log` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NOT NULL,
  `article_id` INT NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY `uk_ul` (`user_id`,`article_id`)
) COMMENT='点赞';

INSERT INTO `like_log` (`user_id`,`article_id`,`created_at`) VALUES
(3,1,'2025-10-02 09:30:00'),(3,2,'2025-10-09 17:30:00'),(3,4,'2025-10-23 22:10:00'),
(4,2,'2025-10-10 18:00:00'),(4,4,'2025-10-25 13:00:00'),(4,5,'2025-11-03 22:30:00'),
(5,1,'2025-10-04 09:00:00'),(5,6,'2025-11-12 10:00:00'),(5,7,'2025-11-20 12:00:00'),
(6,2,'2025-10-11 11:00:00'),(6,10,'2025-12-13 18:00:00'),
(7,9,'2025-12-04 21:00:00'),(7,12,'2025-12-29 21:00:00'),
(8,4,'2025-10-26 11:00:00'),(8,11,'2025-12-21 12:00:00'),
(9,3,'2025-10-17 15:00:00'),(9,13,'2026-01-06 11:00:00'),
(11,15,'2026-01-21 13:00:00'),(12,9,'2025-12-05 22:00:00'),
(3,17,'2025-11-09 10:00:00'),(3,18,'2025-12-16 14:00:00'),
(4,19,'2025-11-29 10:00:00'),(4,20,'2025-12-23 12:00:00'),
(5,21,'2025-12-06 09:00:00'),(5,22,'2026-01-09 22:00:00'),
(6,23,'2025-12-19 13:00:00'),(6,24,'2026-01-16 22:00:00'),
(10,17,'2025-11-09 11:00:00'),(11,18,'2025-12-17 09:00:00');

-- ----------------------------
-- 公告
-- ----------------------------
CREATE TABLE `notice` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `title` VARCHAR(200) NOT NULL,
  `cover` VARCHAR(255) DEFAULT '/uploads/default_cover.png',
  `content` TEXT,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) COMMENT='公告';

INSERT INTO `notice` (`title`,`cover`,`content`,`created_at`) VALUES
('网站正式上线','/uploads/default_cover.png','感谢大家的支持，本博客网站正式上线，欢迎大家注册使用。','2025-10-01 09:00:00'),
('社区评论规范','/uploads/default_cover.png','为营造良好的讨论氛围，请各位用户文明发言。','2025-10-20 14:30:00'),
('新增收藏与点赞功能','/uploads/default_cover.png','本周更新：上线了文章收藏和点赞功能，欢迎体验。','2025-11-15 18:00:00'),
('元旦放假通知','/uploads/default_cover.png','元旦期间技术值班同学保持在线，祝大家新年快乐！','2025-12-30 17:00:00'),
('2026 年第一次版本更新','/uploads/default_cover.png','本次更新优化了首页性能与移动端适配。','2026-01-10 10:00:00');

-- ----------------------------
-- 轮播图
-- ----------------------------
CREATE TABLE `banner` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `title` VARCHAR(100) NOT NULL,
  `image` VARCHAR(255) NOT NULL,
  `link` VARCHAR(255) DEFAULT '',
  `sort` INT NOT NULL DEFAULT 0,
  `status` TINYINT NOT NULL DEFAULT 1,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) COMMENT='轮播图';

INSERT INTO `banner` (`title`,`image`,`link`,`sort`,`status`,`created_at`) VALUES
('Python 系列专栏','/uploads/banner1.jpg','/article-detail.html?id=2',1,1,'2025-10-05 09:00:00'),
('旅行的意义','/uploads/banner2.jpg','/article-detail.html?id=4',2,1,'2025-10-25 14:00:00'),
('深夜食堂','/uploads/banner3.jpg','/article-detail.html?id=5',3,1,'2025-11-05 19:00:00');

-- ----------------------------
-- 反馈
-- ----------------------------
CREATE TABLE `feedback` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NOT NULL,
  `content` VARCHAR(1000) NOT NULL,
  `reply` VARCHAR(1000) DEFAULT '',
  `status` TINYINT NOT NULL DEFAULT 0 COMMENT '0待处理 1已回复',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `replied_at` DATETIME NULL
) COMMENT='用户反馈';

INSERT INTO `feedback` (`user_id`,`content`,`reply`,`status`,`created_at`,`replied_at`) VALUES
(3,'希望能加上夜间模式','感谢建议，下个版本会上线。',1,'2025-10-12 09:00:00','2025-10-13 10:00:00'),
(4,'文章详情页字体偏小','已调整字体大小。',1,'2025-11-02 14:00:00','2025-11-03 09:30:00'),
(5,'希望支持 Markdown 编辑','正在评估中。',1,'2025-11-20 21:00:00','2025-11-22 09:00:00'),
(7,'移动端体验有点卡','',0,'2025-12-15 18:00:00',NULL),
(8,'请增加文章导出 PDF 功能','',0,'2026-01-04 11:00:00',NULL),
(4,'登录后跳转有时较慢，能否优化下？','已优化登录跳转逻辑，请重新体验。',1,'2025-11-08 10:00:00','2025-11-09 09:00:00'),
(6,'希望能增加文章字数统计','已加入下版本规划。',1,'2025-12-02 16:00:00','2025-12-03 10:30:00'),
(9,'夜间模式什么时候上线？','正在设计中，敬请期待。',1,'2025-12-25 21:00:00','2025-12-26 09:00:00'),
(10,'评论支持表情就更好了','',0,'2026-01-18 11:00:00',NULL),
(11,'希望文章详情页能加目录导航','',0,'2026-01-25 14:00:00',NULL),
(12,'移动端图片显示不全','',0,'2026-02-02 18:00:00',NULL);

-- ----------------------------
-- 操作日志
-- ----------------------------
CREATE TABLE `op_log` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NOT NULL,
  `username` VARCHAR(50) DEFAULT '',
  `action` VARCHAR(200) NOT NULL,
  `ip` VARCHAR(50) DEFAULT '',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) COMMENT='操作日志';

INSERT INTO `op_log` (`user_id`,`username`,`action`,`ip`,`created_at`) VALUES
(1,'admin','登录系统','127.0.0.1','2025-10-01 09:00:00'),
(1,'admin','新增分类: 技术分享','127.0.0.1','2025-10-01 09:10:00'),
(2,'editor','发布文章: Flask 框架快速上手指南','192.168.1.101','2025-10-08 14:15:00'),
(2,'editor','发布文章: MySQL 索引设计实战','192.168.1.101','2025-10-15 19:40:00'),
(1,'admin','禁用用户: zhengshi','127.0.0.1','2025-12-06 10:00:00'),
(1,'admin','回复反馈: id=3','127.0.0.1','2025-11-22 09:00:00'),
(2,'editor','登录系统','192.168.1.101','2025-12-12 11:50:00'),
(1,'admin','新增轮播图: Python 系列专栏','127.0.0.1','2025-10-05 09:00:00'),
(2,'editor','发布文章: Django 与 Flask 怎么选','192.168.1.101','2026-01-05 14:00:00'),
(1,'admin','登录系统','127.0.0.1','2026-01-15 08:30:00');

-- ----------------------------
-- 重算文章 comment_count / like_count
-- ----------------------------
UPDATE `article` SET `comment_count`=(SELECT COUNT(*) FROM `comment` WHERE `comment`.`article_id`=`article`.`id`);
UPDATE `article` SET `like_count`=(SELECT COUNT(*) FROM `like_log` WHERE `like_log`.`article_id`=`article`.`id`);

-- 完成
SELECT '数据库初始化完成' AS msg;
