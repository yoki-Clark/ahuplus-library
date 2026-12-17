# 安大+学习资料库

> **免责声明（请先阅读）**
> 本项目是学生自发收集、分类与整理的学习资料合集，**不是安徽大学、各学院或任何任课教师的官方资料库**，
> 与学校无隶属或授权关系。所有资料的版权归原作者、任课教师及上游 GitHub 仓库贡献者所有；
> 本项目仅做索引、分类与汇总整理，不主张对原始内容的版权，也不用于商业盈利。资料仅供个人学习交流参考，
> 请遵守学术诚信，勿用于售卖、代写、抄袭等用途。
> **若你是作者或权利人，不希望资料被收录或转载，请联系 `ahuplus@ahuplus.online`（或提交 GitHub Issue），
> 注明仓库与文件路径，核实后会尽快删除相关内容（侵删）。**

## 这是什么

「安大+学习资料库」汇总安徽大学学生 / 学院公开维护在 GitHub 上的学习资料仓，按**课程**整理（学院只作来源标签）、按内容 SHA-256 去重、统一命名，并拆成 9 个内容分仓，方便同学们按课程查找复习资料；同时作为「安大+」App 资料库页面的索引来源。

- **以课程为中心**：跨学院重复的公共课合并去重（高等数学、大学物理、概率论与数理统计等）。
- **规模**：原始整理快照 2026-12-15，清洗去重后 **9,622 条**资料、约 **12.24 GB**，覆盖 **230 门**课程。
- **保留溯源**：每条资料在 `manifest.json` 中记录主来源与全部来源的上游仓库、原始路径、commit 与 GitHub 链接。
- **非官方、仅整理**：本项目不生产、不修改原始资料，也不代表任何上游仓库或学校的立场；如你更喜欢原仓库的浏览体验，请直接访问各上游仓库并给作者 Star。

## 面向读者

- **找资料的同学**：按下方「内容分仓」进入相应目录，或通过「安大+」App 的「资料库」按课程搜索。建议优先访问上游原仓获取并给原作者 Star；留意课程年份与适用版本，资料仅供复习参考，请遵守学校学术诚信规定。
- **原作者 / 上游维护者**：本资料库只整理公开仓库里已有的资料，并在各分仓 `NOTICE.md` 与 `manifest.json` 中保留上游链接、快照 commit 与原路径。如不希望你的仓库或某份资料被收录，请按上方方式联系我们删除或调整。
- **开发者 / 维护者**：见下方「目录结构」与「更新与维护」。

## 内容分仓（9 个）

| 小仓 | 内容 | 文件数 | 大小 |
|---|---|---:|---:|
| [`ahu-materials-career`](https://github.com/yoki-Clark/ahu-materials-career) | 升学与发展（保研、考研、竞赛、转专业、飞跃手册与经验攻略） | 976 | 927.3 MB |
| [`ahu-materials-foundation`](https://github.com/yoki-Clark/ahu-materials-foundation) | 学科基础（数据结构、离散数学、操作系统、网络、电路模电数电、计组微机、信号复变制图） | 1886 | 1.67 GB |
| [`ahu-materials-major-engineering`](https://github.com/yoki-Clark/ahu-materials-major-engineering) | 学院专业 · 工学（计算机与人工智能 / 电子信息与集成电路 / 互联网与网络空间安全） | 2136 | 2.09 GB |
| [`ahu-materials-major-sbi`](https://github.com/yoki-Clark/ahu-materials-major-sbi) | 学院专业 · 石溪学院（单独） | 1921 | 2.53 GB |
| [`ahu-materials-major-science`](https://github.com/yoki-Clark/ahu-materials-major-science) | 学院专业 · 理学（数学与统计 / 物理与光电） | 269 | 455.0 MB |
| [`ahu-materials-major-wendian`](https://github.com/yoki-Clark/ahu-materials-major-wendian) | 学院专业 · 文典学院（单独） | 392 | 948.4 MB |
| [`ahu-materials-public`](https://github.com/yoki-Clark/ahu-materials-public) | 公共课（高等数学、线性代数与概率论、大学物理、英语思政通识、程序设计） | 1878 | 2.80 GB |
| [`ahu-materials-textbooks-review`](https://github.com/yoki-Clark/ahu-materials-textbooks-review) | 教材与电子书 | 29 | 774.7 MB |
| [`ahu-materials-tools`](https://github.com/yoki-Clark/ahu-materials-tools) | 工具与模板（模板、脚本、学生手册与培养方案） | 135 | 110.7 MB |

上表小仓名称即 GitHub 仓库链接，均为独立公开仓库。每个分仓都有独立的 `README.md`（内容、面向读者、上游来源与免责声明）、`NOTICE.md`（各上游原仓声明与整理标记说明）与 `manifest.json`（逐文件清单，含 sha256、类型、册别/期次、原路径与上游链接）。完整清单见 [`catalog/REPOS.md`](https://github.com/yoki-Clark/ahuplus-library/blob/main/catalog/REPOS.md)。

## 上游来源与致谢（16 个）

本资料库整理自以下公开 GitHub 仓库（快照日期 2026-12-15）。感谢各位维护者与贡献者的分享；各仓快照 commit、完整原仓声明与联系方式见 `sources.json` 及各分仓 `NOTICE.md`。

- **`cs` · [TenMoons/AHU-CS-Repository](https://github.com/TenMoons/AHU-CS-Repository)**（计算机科学与技术学院）
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：README 未见传播限制条款，鼓励同学共同维护；仓库无正式许可，内容版权默认归各原作者所有。
- **`ai` · [DylanAo/AHU-AI-Repository](https://github.com/DylanAo/AHU-AI-Repository)**（人工智能学院）
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：README：仓库在任何情况下都开源且免费；可以随便使用、下载、修改并免费无条件分享给其他同学；不接受出版的电子书类；唯一发布地址是 GitHub，不希望他人以 DylanAo 名义分发。
- **`ic` · [Tonyseth/AHU-IC-Design-personal-Repository](https://github.com/Tonyseth/AHU-IC-Design-personal-Repository)**（集成电路学院）
  - 许可：无标准 LICENSE；仅 FigureBest_licence.md（针对脚本）
  - 原仓说明：README：请不要擅自出售本仓库中的任何资料；可以自由使用/下载/免费无条件与其他同学分享；不接受安大老师的 PPT。SEU-ic考研资料/README.md：资料仅供学习参考使用，请勿用于其他任何用途。
- **`ee` · [HarryWeasley3/AHU-EE-Repository](https://github.com/HarryWeasley3/AHU-EE-Repository)**（电子信息工程学院）
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：README：所有内容都来源于网络。无其他明文使用条款。
- **`internet` · [Zeraora-807/AHU-Internet-Exams-Archive](https://github.com/Zeraora-807/AHU-Internet-Exams-Archive)**（互联网学院）
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：README：仓库资料仅供个人学习和内部交流使用；请勿将资料用于商业用途或不当传播；请尊重原作者版权并遵守学校规定和学术诚信要求。另有目录名明确写着『这些课件请不要肆意传播！谢谢合作！』。
- **`sbi` · [UponNoise/AHU_SBI](https://github.com/UponNoise/AHU_SBI)**（石溪学院）
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：README：资料仅供个人学习、复习和备份；禁止用于售卖、代写、抄袭、批量搬运或冒充官方资料。repository_policy 中 privacy.action=exclude（排除身份信息，禁止改名隐藏身份）。仓库含课程索引脚本与 63 门课程清单。
- **`math` · [QWBO111/AHU-Math](https://github.com/QWBO111/AHU-Math)**（数学科学学院）
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：README：安徽大学数学科学学院本科核心课程学习资料与历年试卷整理共享；未见禁止转载条款，但无正式许可。
- **`physics` · [zijianzhaoustc/physics-and-optoelectronic-anhui-university-](https://github.com/zijianzhaoustc/physics-and-optoelectronic-anhui-university-)**（物理与光电工程学院）
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：README：资料为无私分享，仅供下载自用，请不要广泛外传。
- **`wendian` · [classmatezhu/AHU-Course](https://github.com/classmatezhu/AHU-Course)**（文典学院）
  - 许可：GPL-3.0（仓库 LICENSE）；README 注明其他部分版权归各自作者
  - 原仓说明：README：本项目完全免费，如发现有人兜售请及时举报；其他部分版权归属于其各自的作者。
- **`cs_extra` · [AnEscapedKFC/AHU-CS](https://github.com/AnEscapedKFC/AHU-CS)**（计算机科学与技术学院（补充））
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：README 仅写『安徽大学计科院部分资料』，无其他条款。
- **`leap` · [AHUer-LeapLap/Impart-Inherit](https://github.com/AHUer-LeapLap/Impart-Inherit)**（安徽大学飞跃手册）
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：安徽大学飞跃手册（www.ahu.wiki）Markdown 文档与图片；README 未见许可条款。
- **`security` · [LaPhilosophie/AHU-CyberSecurity](https://github.com/LaPhilosophie/AHU-CyberSecurity)**（信息安全专业攻略）
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：README 为信息安全专业本科生攻略/学习路线与课程资料；2022 年后未更新；含推荐书单与版权书 PDF（如鸟哥的 Linux 私房菜）。
- **`report_tpl` · [nchmz/Template-for-AHU-report](https://github.com/nchmz/Template-for-AHU-report)**（实验报告/课程设计 LaTeX 模板）
  - 许可：GPL-3.0（仓库 LICENSE）
  - 原仓说明：README + GPL-3.0 LICENSE；安徽大学电子信息工程学院课程设计/实验报告 LaTeX 模板。
- **`elec_exp` · [nchmz/Electronic-circuit-experiments](https://github.com/nchmz/Electronic-circuit-experiments)**（电子线路实验资料）
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：README：安徽大学电子信息工程学院电子线路实验资料；无其他条款。
- **`thesis` · [Monoceros393/AHUThesis](https://github.com/Monoceros393/AHUThesis)**（硕士学位论文 LaTeX 模板）
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：README 为安徽大学硕士学位论文 LaTeX 模板；无使用限制条款。
- **`kaoyan` · [banana1024/ahu](https://github.com/banana1024/ahu)**（计算机专业考研真题（2019））
  - 许可：无 LICENSE 文件（未声明开源许可）
  - 原仓说明：README：作者整理的安徽大学计算机专业初试/复试真题，反对倒卖；仓库另含 v2ray 目录（与学习资料无关）。

## 版权与免责声明（侵删）

1. 本项目为个人 / 学习项目收集整理的资料合集，**非官方发布**，不代表安徽大学、各学院、任课教师或任何上游仓库的立场。
2. 所有资料版权归原作者、任课教师及上游仓库贡献者所有；本项目不主张版权或所有权。
3. 资料仅供个人学习与复习交流，禁止用于商业售卖、代写、抄袭、冒充官方或其他不当用途。
4. 请尊重各上游仓库的原仓声明（各分仓 `NOTICE.md` 有完整转录）；如原仓声明与本项目做法冲突，请以原仓声明为准并联系我们处理。
5. **侵权处理（侵删）**：若你是作者或权利人，认为本项目收录的内容侵犯了你的权益或你不希望被转载，请发送邮件至 `ahuplus@ahuplus.online` 或提交 GitHub Issue，注明仓库名、文件路径 / 名称、原始链接与联系方式；核实后会尽快删除对应内容、整条记录或调整展示方式。
6. 本项目资料来自网络与公开仓库，可能不完整、有错漏或已过时，不构成任何保证。

## 目录结构

```text
资料库主仓/（元数据仓，本仓库）
├─ README.md             # 本文件：项目说明、来源致谢与免责声明
├─ sources.json          # 16 个上游仓库元数据（地址、许可、原仓说明、联系方式）
├─ upstream_state.json   # 上次同步的上游 commit 快照
├─ catalog/              # 整理后的总索引与统计（catalog.json、category_stats.md、REPOS.md 等）
├─ scripts/              # 上游增量更新、调查、分类、校验与小仓生成脚本
├─ normalization/        # 精细化目录/命名映射
└─ reports/              # 调查与统计报告

// 本地整理工作区另含（不随元数据主仓提交）：
repos/                   # 9 个独立内容分仓（各自 git 仓库，发布到 GitHub）
raw/                     # 上游原始快照，仅用于本地整理与复核
```

## 更新与维护（给维护者）

资料库整理脚本只依赖 Python 3 标准库；从主仓根目录执行：

```bash
# 查看 / 拉取上游增量（按 upstream_state.json 只拉变更，不重新 clone）
python -I scripts/update_upstream.py --check
python -I scripts/update_upstream.py --dry-run
python -I scripts/update_upstream.py

# 手动分步重建索引与分仓
python -I scripts/inventory.py raw reports/inventory.json
python -I scripts/build_catalog.py
python -I scripts/validate_normalization.py
python -I scripts/build_repos.py --clean

# 仅重新生成各分仓 README / NOTICE（不改动资料文件）
python -I scripts/build_repos.py --docs-only
```

来源元数据见 `sources.json`，各分仓的来源声明与整理标记见对应仓库的 `NOTICE.md` 与 `manifest.json`。

## 问题反馈与致谢

- 资料有误、链接失效、分类建议或侵权撤下，都欢迎通过 GitHub Issue 或邮箱 `ahuplus@ahuplus.online` 联系；撤下申请请注明仓库与文件路径，核实后会尽快处理（侵删）。
- 再次感谢 16 个上游仓库的维护者与贡献者，以及所有分享资料的同学。
