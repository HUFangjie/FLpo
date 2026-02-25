# FL Poison Bench

一个可扩展、插件式（抽插式）的联邦学习投毒攻击与拜占庭防御测试平台（FedAvg 参数上传范式），包含 **CLI + Web 控制台**。

## 功能概览
- YAML + 插件注册表 + 插件 Schema 驱动实验。
- 插件类别：Dataset / Partitioner / Model / Trainer / Aggregator / Attack / Defense / Metrics。
- 默认实验：MNIST + CNN + FedAvg，支持 clean 与 sign-flip。
- FastAPI 后端异步运行实验，WebSocket 实时日志与指标。
- React+TS+Vite+MUI 前端，动态渲染插件参数表单。

## 项目结构
见仓库目录：`flbench/`(核心+插件), `server/`(API/调度/存储), `web/`(前端), `configs/`(示例配置), `scripts/`。

## 快速开始（本地）
```bash
pip install -r requirements.txt
python run.py --config configs/mnist_fedavg_clean.yaml
python run.py --config configs/mnist_fedavg_signflip.yaml
```
产物输出到 `runs/<exp_name_timestamp>/`：
- `config_resolved.yaml`
- `metrics.csv`
- `metrics.json`
- `stdout.log`
- `model_final.pt`

## Web 开发模式
```bash
# 终端1
uvicorn server.app:app --reload --host 0.0.0.0 --port 8000
# 终端2
cd web && npm install && npm run dev
```

## 同域部署（推荐）
```bash
bash scripts/build_web.sh
uvicorn server.app:app --host 0.0.0.0 --port 8000
```
访问 `http://<服务器IP>:8000/`。

## 云服务器部署
1. 安装 Python3.10+ / Node18+。
2. 开放安全组端口（示例 8000）。
3. 执行：
```bash
bash scripts/build_web.sh
bash scripts/start.sh
```
4. 浏览器访问：`http://<公网IP>:8000/`。

## Web 控制台说明
- **Experiments**：历史实验列表与状态。
- **New Experiment**：分插件选择与动态参数填写，一键 Run。
- **Experiment Detail**：实时日志、指标曲线、产物下载、复现实验（可基于当前配置再创建一次）。

## 配置字段说明
关键字段：
- `experiment`：`name/seed/rounds/device(auto|cpu|cuda)`
- `federated`：`num_clients/frac_participate/local_epochs/batch_size/lr`
- `dataset/partitioner/model/trainer/aggregator/attack/defense`
- `metrics`：列表，支持多插件

## 新增插件（示例：Attack）
1. 在 `flbench/plugins/attacks/new_attack.py` 创建类：实现 `name/description/default_config/schema/validate_config/apply`。
2. 在文件末尾调用 `register_attack("new_attack", NewAttackPlugin)`。
3. 在 `flbench/plugins/__init__.py` 导入该模块用于自动注册。
4. 前端会自动从 `/api/plugins` 与 `/api/plugins/{category}/{name}` 拉取并显示。

## 常见问题
- **CUDA 不可用**：`device:auto` 会自动退回 CPU。
- **端口访问失败**：检查防火墙与云安全组是否放行 8000。
- **不要直接公网暴露生产环境**：当前为单机 MVP，建议后续加鉴权与任务隔离（Celery/K8s）。
