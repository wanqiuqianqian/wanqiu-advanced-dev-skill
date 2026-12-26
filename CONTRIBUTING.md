# 贡献指南（Contributing）

感谢你愿意完善 wanqiu-advanced-dev-skill。提交前请先读完本页。

## 许可约定（重要）

- 本仓库采用 **CC BY-NC-SA 4.0（署名-非商业性使用-相同方式共享）**，**禁止商用**。
- 提交 Issue / Pull Request 即表示你同意：你的贡献按同一协议（CC BY-NC-SA 4.0）发布，
  并保证你有权提交该内容。
- 商业使用须事先取得版权所有者 wanqiuqianqian 的书面许可。

## 可以贡献什么

1. **成功案例**：按 `senior-software-dev/references/case-evolution-template.md` 的格式新增案例，
   必须脱敏（`security_sanitized: true`），剥离密钥、内部域名、账号与敏感数据，
   并附真实可复现的验证命令。
2. **工程守则**：对 `senior-software-dev/SKILL.md` 与 `senior-software-dev/references/` 的修改，请在 PR 中说明
   适用边界、反例与验证方式，经复核后再合入主规范。
3. **脚本**：`senior-software-dev/scripts/evolve_case.py` 保持零依赖（仅 Python 标准库），
   改动须附可复现的命令示例并实测通过。

## 提交流程

1. Fork 本仓库，从 `main` 切出功能分支。
2. 小步提交：一件事一个 PR，标题说清改了什么。
3. 本地自查：
   - 文档链接与仓库结构树保持一致；
   - `python3 senior-software-dev/scripts/evolve_case.py --help` 能正常运行；
   - 新增案例能被 `python3 senior-software-dev/scripts/evolve_case.py search` 检索到。
4. 发起 PR，说明改动范围、验证结果与未验证项。

## 行为准则

- 就事论事，尊重不同技术栈的取舍；
- 不提交任何密钥、令牌、手机号、验证码或他人隐私数据；
- 引用第三方内容时注明来源与原协议。
