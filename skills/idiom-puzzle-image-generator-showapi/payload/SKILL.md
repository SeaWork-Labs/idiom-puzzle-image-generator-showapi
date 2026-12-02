---
name: idiom-puzzle-image-generator-showapi
description: 根据指定成语（或缺省时按难度随机抽取）自动生成“看图猜成语”题目图片，闭环输出题目图、成语答案、释义、质量评分与表意评估反馈；适用于成语教学课件、课堂互动游戏、益智猜谜内容创作、亲子娱乐、纸面游戏卡片制作场景
dependency:
  python: []
---

# 看图猜成语游戏

## 任务目标
- 根据指定成语（或按难度随机抽取）一键生成“看图猜成语”题目图片，同步输出成语答案与释义
- 具备合规校验、成语画面拆解、英文生图提示词生成、图像生成、图片质量与表意评估的闭环能力
- 触发场景：成语教学课件制作、课堂/亲子互动猜谜出题、益智内容创作、纸面游戏卡片生成

## API 信息
- 真实执行接口（异步提交）：`POST https://route.showapi.com/flow/execute/6a856cb43c51f20e38002629?appKey={你的AppKey}&mode=async`，JSON Body 包含 `idiom`、`image_style`、`difficulty`
- 任务查询接口（轮询）：`GET https://route.showapi.com/flow/task/query/{task_id}?appKey={你的AppKey}`
- 模拟体验接口（无 appKey）：`POST https://www.showapi.com/_nuxt3/api/2405-105`，Body：`{"flow_id":"6a856cb43c51f20e38002629"}`
- 计费参考：约 0.05 元/次（含模型推理价格），以平台实际计费为准
- 内部模型链路：合规校验（prompt_guardian）→ 题目规划（idiom_puzzle_planner）→ 提示词生成→ 图像生成（musesteamer-air-image，1024x1024）→ 质量评估（image_quality_evaluate）

## 能力组成

### 能力流程描述
本技能围绕“看图猜成语”纸面游戏出题场景，构建了从参数校验到成图评估的闭环流水线，整体链路如下：

1. **合规校验优化**：对用户输入的成语、图片风格、难度参数进行合规校验与优化，过滤违规表达，保障内容安全可用。
2. **题目规划与画面拆解**：接收成语、图片风格、难度三类参数；若成语缺省，则按难度自动抽取目标成语；将成语语义拆解为可绘制的视觉元素并完成难度分配，同时产出成语释义，形成猜谜题目蓝图。
3. **生成英文生图提示词**：基于成语上下文、难度与拆解出的视觉元素，生成优化的英文生图提示词，约束画面符合猜谜逻辑（避免直白呈现）与画风一致性。
4. **启动图片生成任务（MuseSteamer）**：调用 musesteamer-air-image 图像生成模型，以 1024x1024 尺寸发起图片生成任务。
5. **轮询图片生成状态**：以 5 秒间隔轮询任务状态，超时上限 1200 秒，直至 `task_status === 'SUCCEEDED'` 取得图片结果 URL。
6. **图片质量与表意评估**：将生成图片交由多模态视觉模型评估：画面是否合理表达该成语、难度是否适中（不出现“衣服上天字”等直白表现）、画风是否符合要求，输出 0-100 质量评分与修改建议。

数据流转方式：用户输入参数经合规校验后写入题目规划模块；规划产出的成语信息与视觉元素逐级传递至提示词生成、图像生成模块；图片生成结果回流至评估模块形成质量闭环；最终将题目图片 URL、成语答案、释义、质量评分、评估反馈汇总输出。人机协作节点：用户可指定成语/风格/难度（均选填，支持全缺省随机出题），拿到结果后可依据评估反馈决定采用或调参重新生成。

### 技能能力组成流程图

```mermaid
flowchart TD
    A["用户输入<br/>idiom(选填) / image_style / difficulty"] --> B["合规校验优化<br/>prompt_guardian"]
    B --> C["题目规划与画面拆解<br/>idiom_puzzle_planner<br/>(idiom为空时按难度随机抽取)"]
    C --> D["生成英文生图提示词<br/>generate_drawing_prompt"]
    D --> E["启动图片生成任务<br/>MuseSteamer · 1024x1024"]
    E --> F["轮询图片生成状态<br/>间隔5s / 超时1200s"]
    F -->|"task_status === 'SUCCEEDED'"| G["图片质量与表意评估<br/>image_quality_evaluate"]
    F -->|"失败/超时"| E
    G --> H["结构化输出<br/>generated_image_url / idiom / idiom_explanation<br/>quality_score / evaluation_feedback"]
```

官方流程图参考：

![技能能力组成流程图](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a856cb43c51f20e38002629/snapshot/flow_chart/b976bbd11e.jpg?t=1787129648)

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 代码读取凭证：脚本优先通过环境变量 `SHOWAPI_APP_KEY` 读取 AppKey，未设置时则在运行中交互式输入
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## 入参说明
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| idiom | string | 否 | "" | 用户指定的成语答案。若为空，系统将根据难度自动生成 |
| image_style | string | 否 | 扁平插画 | 期望生成的图片风格，直接透传给生图提示词以约束视觉一致性 |
| difficulty | string | 否 | 低 | 猜成语的难度级别：高、中、低。若难度高，系统可能会抽取较生僻的成语 |

## 出参说明
| 字段名 | 类型 | 说明 |
|---|---|---|
| generated_image_url | url | 最终生成的看图猜成语题目图片链接（1024x1024） |
| idiom | string | 当前题目的正确成语 |
| idiom_explanation | string | 成语的详细解释 |
| quality_score | integer | 生成图片与成语表意匹配度的评分（0-100） |
| evaluation_feedback | string | 系统对生成图片表意准确度及难度是否适中的综合评价 |

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a856cb43c51f20e38002629"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现生成的看图猜成语题目图片。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   确认要出题的成语（选填，留空则系统按难度随机抽取）、期望的图片风格（默认“扁平插画”）、难度级别（高/中/低，默认“低”）。

2. **异步提交生成任务**
   调用脚本异步执行题目图片生成任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --idiom "画蛇添足" --image-style "扁平插画" --difficulty "低" --async
   ```
   全缺省调用（系统按难度随机抽取成语）：
   ```bash
   python scripts/execute_task.py --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```
4. 等待结果完成
   必须轮询直到完成。

5. **结果解析与落地应用**
   提取题目图片 URL（generated_image_url）、成语答案、释义；结合质量评分与评估反馈判断题目是否可直接使用，评分偏低或表意过于直白时可调整参数重新生成。

6. 生成html页面
   生成一个简单的html页面来融合返回的主要信息，特别是图片（题目图片直接展示，答案与释义可折叠隐藏以保留猜谜趣味）。

## 使用示例
### 示例1：指定成语出题
- 输入：指定成语“守株待兔”，生成看图猜成语题目
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：题目图片+成语答案+释义+质量评分+评估反馈
- 配置要点：idiom="守株待兔"，image_style="扁平插画"，difficulty="低"

### 示例2：按难度随机出题
- 输入：不指定成语，难度“中”，由系统随机抽取成语并生成题目
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：随机中等难度成语的题目图片及配套解析
- 配置要点：idiom 留空，difficulty="中"；难度“高”可能抽取较生僻成语

### 示例3：批量生成课堂题库
- 输入：为成语课堂批量生成多道看图猜成语题目
- 流程：按不同成语/难度多次“异步提交 → 轮询查询”
- 产出：多张题目图片组成的题库，可直接打印为纸面游戏卡片
- 配置要点：切换 idiom 或 difficulty 多次调用；可指定不同 image_style 丰富画风

## 生成效果示例
### 描述
技能运行成功后，输出一份结构化的“看图猜成语”题目数据：包含最终生成的 1024x1024 题目图片 URL（generated_image_url）、该题的正确成语答案、成语释义、多模态大模型对图片的 0-100 质量评分，以及针对“画面表意是否合理、难度是否适中（不直白）、画风是否符合要求”的评估反馈。图片以 URL 形式返回，可直接嵌入 HTML 页面、教学课件或打印为纸面游戏卡片；答案与释义可用于校对或制作答案页。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

以下为该技能生成的看图猜成语题目效果示例：

![看图猜成语题目示例1](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a856cb43c51f20e38002629/snapshot/caseImgs/5f0974fc42.jpg?t=1787129591)

![看图猜成语题目示例2](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a856cb43c51f20e38002629/snapshot/caseImgs/90f2b66025.jpg?t=1787129591)

![看图猜成语题目示例3](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a856cb43c51f20e38002629/snapshot/caseImgs/17a220fb42.jpg?t=1787129592)

![看图猜成语题目示例4](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a856cb43c51f20e38002629/snapshot/caseImgs/0d9902970b.jpg?t=1787129592)

接口返回的 JSON 数据形态示例（字段值为示例数据，以实际返回为准）：

```json
{
  "showapi_res_body": {
    "generated_image_url": "https://oss.showapi.com/.../generated_image.jpg",
    "idiom": "画蛇添足",
    "idiom_explanation": "比喻做了多余的事，非但无益，反而不合适；也比喻虚构事实，无中生有。",
    "quality_score": 88,
    "evaluation_feedback": "画面通过人物给已画好的蛇添加脚部的场景暗示成语含义，未出现文字等直白提示，难度适中；扁平插画风格与要求一致，色彩明快，表意准确。"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交看图猜成语题目生成任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "generated_image_url": "最终生成的看图猜成语题目图片URL",
    "idiom": "当前题目的正确成语答案",
    "idiom_explanation": "该成语的释义",
    "quality_score": 88,
    "evaluation_feedback": "多模态大模型给出的图片表意评估反馈"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```
说明：任务处理中时查询仅返回进行中状态；任务完成后 showapi_res_body 中返回上述完整结果字段。

## 异常说明
| 异常场景 | 现象/报错 | 处理建议 |
|---|---|---|
| 未配置 AppKey | 提示“未检测到环境变量 SHOWAPI_APP_KEY”并要求交互输入 | 按「前置准备-鉴权配置」通过手机验证获取 AppKey，或设置环境变量 SHOWAPI_APP_KEY |
| AppKey 为空/无效 | 抛出“AppKey 不能为空”或 API 鉴权错误 | 重新获取并配置有效 AppKey |
| 入参不合法 | 抛出“difficulty 仅支持 高 / 中 / 低” | 检查 difficulty 取值；idiom 建议传入常用四字成语 |
| 任务未完成即查询 | 查询返回进行中状态，无结果字段 | 继续轮询直至任务完成（图片生成轮询超时上限 1200 秒） |
| 图片生成超时/失败 | 轮询超过 1200 秒未成功或任务状态失败 | 调整参数后重新提交任务 |
| 网络异常 | 抛出 HTTP请求失败 / 请求失败 / 请求异常 | 检查网络连接后重试 |

## 注意事项
1. idiom、image_style、difficulty 均为选填参数；idiom 为空时，系统将根据 difficulty 自动抽取成语。
2. difficulty 可选值为 高、中、低，默认“低”；难度越高，系统可能抽取较生僻的成语。
3. 所有任务**强制异步执行**，不支持同步模式。
4. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
5. 质量评分（0-100）与评估反馈仅作参考；若评分偏低或表意过于直白，建议调整成语、难度或画风后重新生成。
6. 题目图片由 MuseSteamer（musesteamer-air-image）模型生成，尺寸固定为 1024x1024，图片生成轮询超时上限 1200 秒。
7. 本技能按次计费（约 0.05 元/次，含模型推理价格），以平台实际计费为准。
8. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。